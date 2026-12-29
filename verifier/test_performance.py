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
        aggregate_statements = [
            query["sql"]
            for query in captured.captured_queries
            if "LEDGER_INVOICE" in query["sql"].upper()
            and "SUM(" in query["sql"].upper()
        ]
        self.assertTrue(
            aggregate_statements,
            "no SQL statement aggregated invoices in PostgreSQL",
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
        sql = main_invoice_select(captured.captured_queries)
        root, nodes, invoice_nodes = invoice_plan(sql)
        self.assertTrue(nodes)
        self.assertFalse(
            any(node.get("Node Type") == "Sort" for node in nodes),
            f"status-filtered list still sorts: {root}",
        )
        for node in invoice_nodes:
            self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
            self.assertIn(
                "status",
                node.get("Index Cond", ""),
                f"invoice index does not constrain status: {node}",
            )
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
