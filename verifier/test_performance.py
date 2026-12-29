import re

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from verifier.support import (
    explain_json,
    has_index_prefix,
    index_prefixes,
    invoice_plan,
    main_invoice_select,
    request_json,
    seed_scale,
    walk_pages,
)


AS_OF = "2026-12-31"
PERF = "/api/workspaces/perf-600"
DEEP = "/api/workspaces/deep-4000"


class AccessPathPerformanceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed_scale()

    def test_summary_query_budget_with_six_hundred_invoices(self):
        with CaptureQueriesContext(connection) as captured:
            data = request_json(self.client, PERF + "/summary", {"as_of": AS_OF})
        self.assertGreater(data["invoice_count"], 400)
        self.assertLessEqual(
            len(captured.captured_queries),
            6,
            f"summary emitted {len(captured.captured_queries)} SQL statements",
        )

    def test_summary_uses_set_based_invoice_aggregation(self):
        with CaptureQueriesContext(connection) as captured:
            request_json(self.client, PERF + "/summary", {"as_of": AS_OF})
        statements = [query["sql"] for query in captured.captured_queries]
        amount_columns = (
            "TOTAL_CENTS",
            "AMOUNT_CENTS",
            "PAID_CENTS",
            "REFUNDED_CENTS",
            "BALANCE_CENTS",
        )
        aggregate_statements = [
            sql
            for sql in statements
            if "LEDGER_INVOICE" in sql.upper()
            and re.search(
                r"\bSUM\s*\(",
                sql,
                re.IGNORECASE,
            )
            and any(column in sql.upper() for column in amount_columns)
        ]
        self.assertTrue(
            aggregate_statements,
            "no SQL statement summed invoice amounts in PostgreSQL "
            "(COUNT-only or Python-side totals are not accepted)",
        )
        for table, label in (
            ("LEDGER_PAYMENT", "payment"),
            ("LEDGER_REFUND", "refund"),
        ):
            self.assertTrue(
                any(
                    table in sql.upper()
                    and re.search(
                        r"\bSUM\s*\([^)]*AMOUNT_CENTS",
                        sql,
                        re.IGNORECASE,
                    )
                    for sql in statements
                ),
                f"no SQL statement summed {label} amounts in PostgreSQL",
            )
        row_level_amount_fetches = [
            sql
            for sql in statements
            if re.search(r"\bLEDGER_(?:PAYMENT|REFUND)\b", sql, re.IGNORECASE)
            and "AMOUNT_CENTS" in sql.upper()
            and not re.search(r"\bSUM\s*\(", sql, re.IGNORECASE)
        ]
        self.assertEqual(
            row_level_amount_fetches,
            [],
            "payment/refund amount rows were fetched without SQL aggregation",
        )
        row_level_invoice_amount_fetches = [
            sql
            for sql in statements
            if "LEDGER_INVOICE" in sql.upper()
            and any(column in sql.upper() for column in amount_columns)
            and not re.search(r"\bSUM\s*\(", sql, re.IGNORECASE)
        ]
        self.assertEqual(
            row_level_invoice_amount_fetches,
            [],
            "invoice amount rows were fetched without SQL aggregation",
        )

    def test_list_query_budget_with_six_hundred_invoice_workspace(self):
        with CaptureQueriesContext(connection) as captured:
            data = request_json(
                self.client,
                PERF + "/invoices",
                {"as_of": AS_OF, "page_size": 20},
            )
        self.assertEqual(len(data["results"]), 20)
        self.assertLessEqual(
            len(captured.captured_queries),
            5,
            f"invoice page emitted {len(captured.captured_queries)} SQL statements",
        )

    def test_deep_page_query_count_does_not_grow_with_offset(self):
        counts = []
        cursor = None
        for _ in range(12):
            params = {"as_of": AS_OF, "page_size": 50}
            if cursor is not None:
                params["cursor"] = cursor
            with CaptureQueriesContext(connection) as captured:
                body = request_json(self.client, DEEP + "/invoices", params)
            counts.append(len(captured.captured_queries))
            self.assertEqual(len(body["results"]), 50)
            cursor = body["next_cursor"]
            self.assertIsNotNone(cursor)
        self.assertEqual(counts[0], counts[-1])
        self.assertLessEqual(
            max(counts),
            5,
            f"deep page emitted more than five SQL statements: {counts}",
        )

    def test_deep_page_plan_scans_at_most_sixty_invoice_rows(self):
        cursor = None
        for _ in range(12):
            params = {"as_of": AS_OF, "page_size": 50}
            if cursor is not None:
                params["cursor"] = cursor
            with CaptureQueriesContext(connection) as captured:
                body = request_json(self.client, DEEP + "/invoices", params)
            cursor = body["next_cursor"]
        sql = main_invoice_select(captured.captured_queries)
        root, nodes, invoice_nodes = invoice_plan(sql)
        self.assertTrue(root)
        for node in invoice_nodes:
            self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
            self.assertLessEqual(
                node.get("Actual Rows", 0),
                60,
                f"deep page scanned too many invoice rows: {node}",
            )

    def test_invoice_index_prefixes_exist(self):
        prefixes = index_prefixes("ledger_invoice")
        self.assertTrue(
            has_index_prefix("ledger_invoice", ["workspace_id", "due_on", "id"]),
            f"missing (workspace_id, due_on, id) prefix in {prefixes}",
        )
        self.assertTrue(
            has_index_prefix(
                "ledger_invoice", ["workspace_id", "status", "due_on", "id"]
            ),
            f"missing (workspace_id, status, due_on, id) prefix in {prefixes}",
        )

    def test_payment_and_refund_index_prefixes_exist(self):
        payment_prefixes = index_prefixes("ledger_payment")
        refund_prefixes = index_prefixes("ledger_refund")
        self.assertTrue(
            has_index_prefix("ledger_payment", ["invoice_id", "paid_at"]),
            f"missing (invoice_id, paid_at) prefix in {payment_prefixes}",
        )
        self.assertTrue(
            has_index_prefix("ledger_refund", ["invoice_id", "refunded_at"]),
            f"missing (invoice_id, refunded_at) prefix in {refund_prefixes}",
        )

    def test_status_filtered_plan_uses_invoice_index_without_sequential_scan(self):
        with CaptureQueriesContext(connection) as captured:
            body = request_json(
                self.client,
                PERF + "/invoices",
                {"as_of": AS_OF, "status": "open", "page_size": 20},
            )
        self.assertEqual(len(body["results"]), 20)
        self.assertLessEqual(
            len(captured.captured_queries),
            5,
            f"status-filtered list emitted {len(captured.captured_queries)} SQL statements",
        )
        sql = main_invoice_select(captured.captured_queries)
        root, nodes, invoice_nodes = invoice_plan(sql)
        self.assertTrue(nodes)
        self.assertFalse(
            any(node.get("Node Type") == "Sort" for node in nodes),
            f"status-filtered list still sorts: {root}",
        )
        for node in invoice_nodes:
            self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
        self.assertTrue(
            any(
                node["Node Type"] in ("Index Scan", "Index Only Scan")
                for node in invoice_nodes
            ),
            f"no index scan on ledger_invoice: {root}",
        )

    def test_deep_page_rows_match_independent_database_order(self):
        rows, _ = walk_pages(
            self.client,
            DEEP + "/invoices",
            {"as_of": AS_OF},
            page_size=50,
        )
        self.assertEqual(len(rows), 4000)
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM ledger_invoice
                WHERE workspace_id = 4
                ORDER BY due_on DESC, id DESC
                LIMIT 600
                """
            )
            expected_prefix = [row[0] for row in cursor.fetchall()]
        self.assertEqual([row["id"] for row in rows[:600]], expected_prefix)

    def test_scale_summary_and_list_use_exact_multi_row_sums(self):
        summary = request_json(
            self.client, PERF + "/summary", {"as_of": AS_OF}
        )
        self.assertEqual(
            summary,
            {
                "workspace": {
                    "slug": "perf-600",
                    "name": "Perf 600",
                    "currency": "USD",
                },
                "as_of": AS_OF,
                "invoice_count": 540,
                "open_count": 300,
                "overdue_count": 540,
                "billed_cents": 55178000,
                "paid_cents": 44924280,
                "refunded_cents": 459278,
                "outstanding_cents": 10712998,
                "aging": {
                    "current": 0,
                    "1_30": 498155,
                    "31_60": 512334,
                    "61_plus": 9702509,
                },
                "top_customers": [
                    {
                        "id": 119,
                        "name": "Synthetic Customer 3-19",
                        "outstanding_cents": 1164777,
                    },
                    {
                        "id": 115,
                        "name": "Synthetic Customer 3-15",
                        "outstanding_cents": 1164684,
                    },
                    {
                        "id": 103,
                        "name": "Synthetic Customer 3-03",
                        "outstanding_cents": 1164393,
                    },
                    {
                        "id": 118,
                        "name": "Synthetic Customer 3-18",
                        "outstanding_cents": 1083611,
                    },
                    {
                        "id": 114,
                        "name": "Synthetic Customer 3-14",
                        "outstanding_cents": 1083510,
                    },
                ],
            },
        )
        listing = request_json(
            self.client,
            PERF + "/invoices",
            {"as_of": AS_OF, "q": "INV-PERF-00101", "page_size": 100},
        )
        self.assertEqual(
            listing["results"],
            [
                {
                    "id": 10101,
                    "number": "INV-PERF-00101",
                    "status": "paid",
                    "customer": {
                        "id": 101,
                        "name": "Synthetic Customer 3-01",
                    },
                    "total_cents": 49819,
                    "paid_cents": 49819,
                    "refunded_cents": 415,
                    "balance_cents": 415,
                    "currency": "USD",
                    "issued_on": "2026-04-12",
                    "due_on": "2026-05-12",
                }
            ],
        )
