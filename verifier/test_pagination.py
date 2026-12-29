from datetime import datetime, timezone

from django.db import connection
from django.test import TestCase

from verifier.support import (
    oracle_list,
    request_json,
    seed_small,
    walk_pages,
)


ATLAS = "/api/workspaces/atlas-demo"
AS_OF = "2026-12-31"


class CursorPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed_small()

    def test_cursor_walk_returns_every_row_once_in_contract_order(self):
        rows, pages = walk_pages(
            self.client, ATLAS + "/invoices", {"as_of": AS_OF}, page_size=5
        )
        self.assertEqual(rows, oracle_list(AS_OF))
        self.assertEqual(pages, 3)
        self.assertEqual(len({row["id"] for row in rows}), 14)

    def test_filtered_cursor_walk_keeps_open_filter_and_order(self):
        rows, pages = walk_pages(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "status": "open"},
            page_size=3,
        )
        self.assertEqual(rows, oracle_list(AS_OF, status="open"))
        self.assertEqual(pages, 4)
        self.assertTrue(all(row["status"] == "open" for row in rows))

    def test_cursor_is_rejected_when_filter_set_changes(self):
        first = request_json(
            self.client,
            ATLAS + "/invoices",
            {
                "as_of": AS_OF,
                "q": "INV-2026",
                "overdue": "false",
                "page_size": 2,
            },
        )
        cursor = first["next_cursor"]
        self.assertIsNotNone(cursor)
        variants = [
            {
                "as_of": AS_OF,
                "q": "INV-2026",
                "overdue": "false",
                "status": "open",
                "page_size": 2,
                "cursor": cursor,
            },
            {
                "as_of": AS_OF,
                "q": "INV-2026-001",
                "overdue": "false",
                "page_size": 2,
                "cursor": cursor,
            },
            {
                "as_of": "2026-12-30",
                "q": "INV-2026",
                "overdue": "false",
                "page_size": 2,
                "cursor": cursor,
            },
            {
                "as_of": AS_OF,
                "q": "INV-2026",
                "overdue": "true",
                "page_size": 2,
                "cursor": cursor,
            },
        ]
        for params in variants:
            response = self.client.get(ATLAS + "/invoices", params)
            self.assertEqual(response.status_code, 400, params)
            self.assertEqual(response.json()["error"]["code"], "cursor_filter_mismatch")

    def test_cursor_page_is_stable_when_a_newer_invoice_is_inserted(self):
        first = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "page_size": 3},
        )
        self.assertEqual([row["id"] for row in first["results"]], [6, 14, 5])
        cursor = first["next_cursor"]
        self.assertIsNotNone(cursor)
        with connection.cursor() as db:
            db.execute(
                """
                INSERT INTO ledger_invoice
                    (id, workspace_id, customer_id, number, status,
                     total_cents, issued_on, due_on, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                [
                    19,
                    1,
                    1,
                    "INV-2026-0015",
                    "open",
                    12345,
                    "2026-12-30",
                    "2027-02-01",
                    datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc),
                ],
            )
        second = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "page_size": 3, "cursor": cursor},
        )
        ids = [row["id"] for row in second["results"]]
        self.assertEqual(ids, [10, 4, 12])
        self.assertNotIn(5, ids)

    def test_search_percent_is_treated_as_a_literal_character(self):
        data = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "%", "page_size": 100},
        )
        self.assertEqual(
            [row["id"] for row in data["results"]], [4, 8, 13, 1]
        )
        self.assertTrue(
            all("%" in row["customer"]["name"] for row in data["results"])
        )

    def test_search_underscore_is_treated_as_a_literal_character(self):
        data = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "_", "page_size": 100},
        )
        self.assertEqual([row["id"] for row in data["results"]], [6, 12, 2, 9])
        self.assertTrue(
            all("_" in row["customer"]["name"] for row in data["results"])
        )

    def test_search_is_case_insensitive_across_number_and_customer_name(self):
        by_customer = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "ACME", "page_size": 100},
        )
        by_number = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "inv-2026-0010", "page_size": 100},
        )
        self.assertEqual(
            [row["id"] for row in by_customer["results"]], [4, 8, 13, 1]
        )
        self.assertEqual([row["id"] for row in by_number["results"]], [10])

    def test_search_backslash_and_mixed_wildcards_are_literal(self):
        path = "/api/workspaces/search-demo/invoices"
        checks = {
            "\\": [17],
            "%": [17],
            "_": [17],
            "\\%": [17],
            "\\_": [17],
            "B%k": [],
            "B_k": [],
        }
        for needle, expected_ids in checks.items():
            data = request_json(
                self.client,
                path,
                {"as_of": AS_OF, "q": needle, "page_size": 100},
            )
            self.assertEqual(
                [row["id"] for row in data["results"]],
                expected_ids,
                repr(needle),
            )
