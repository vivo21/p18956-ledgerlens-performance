from django.test import TestCase

from verifier.support import (
    oracle_list,
    request_json,
    seed_small,
)


ATLAS = "/api/workspaces/atlas-demo"
EMPTY = "/api/workspaces/empty-demo"
AS_OF = "2026-12-31"


class SummaryAndListContractTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed_small()

    def test_summary_matches_literal_expectation_at_year_end(self):
        data = request_json(
            self.client, ATLAS + "/summary", {"as_of": AS_OF}
        )
        self.assertEqual(
            data,
            {
                "workspace": {
                    "slug": "atlas-demo",
                    "name": "Atlas Demo",
                    "currency": "USD",
                },
                "as_of": "2026-12-31",
                "invoice_count": 13,
                "open_count": 10,
                "overdue_count": 6,
                "billed_cents": 602000,
                "paid_cents": 300000,
                "refunded_cents": 11500,
                "outstanding_cents": 313500,
                "aging": {
                    "current": 42000,
                    "1_30": 85000,
                    "31_60": 60000,
                    "61_plus": 127000,
                },
                "top_customers": [
                    {"id": 1, "name": "Acme 100% Co", "outstanding_cents": 157000},
                    {"id": 2, "name": "North_Star Ltd", "outstanding_cents": 90000},
                    {"id": 3, "name": "O'Brien & Sons", "outstanding_cents": 47000},
                    {"id": 4, "name": "Harbor Works", "outstanding_cents": 20000},
                ],
            },
        )

    def test_summary_matches_literal_expectation_at_mid_period(self):
        data = request_json(
            self.client, ATLAS + "/summary", {"as_of": "2026-11-05"}
        )
        self.assertEqual(
            data,
            {
                "workspace": {
                    "slug": "atlas-demo",
                    "name": "Atlas Demo",
                    "currency": "USD",
                },
                "as_of": "2026-11-05",
                "invoice_count": 13,
                "open_count": 10,
                "overdue_count": 2,
                "billed_cents": 602000,
                "paid_cents": 40000,
                "refunded_cents": 0,
                "outstanding_cents": 562000,
                "aging": {
                    "current": 440000,
                    "1_30": 122000,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [
                    {"id": 1, "name": "Acme 100% Co", "outstanding_cents": 197000},
                    {"id": 2, "name": "North_Star Ltd", "outstanding_cents": 125000},
                    {"id": 3, "name": "O'Brien & Sons", "outstanding_cents": 121000},
                    {"id": 5, "name": "Zeta Corp", "outstanding_cents": 99000},
                    {"id": 4, "name": "Harbor Works", "outstanding_cents": 20000},
                ],
            },
        )

    def test_summary_before_any_payment_treats_all_open_balances_as_current(self):
        data = request_json(
            self.client, ATLAS + "/summary", {"as_of": "2026-01-01"}
        )
        self.assertEqual(
            data,
            {
                "workspace": {
                    "slug": "atlas-demo",
                    "name": "Atlas Demo",
                    "currency": "USD",
                },
                "as_of": "2026-01-01",
                "invoice_count": 13,
                "open_count": 10,
                "overdue_count": 0,
                "billed_cents": 602000,
                "paid_cents": 0,
                "refunded_cents": 0,
                "outstanding_cents": 602000,
                "aging": {
                    "current": 602000,
                    "1_30": 0,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [
                    {"id": 1, "name": "Acme 100% Co", "outstanding_cents": 237000},
                    {"id": 2, "name": "North_Star Ltd", "outstanding_cents": 125000},
                    {"id": 3, "name": "O'Brien & Sons", "outstanding_cents": 121000},
                    {"id": 5, "name": "Zeta Corp", "outstanding_cents": 99000},
                    {"id": 4, "name": "Harbor Works", "outstanding_cents": 20000},
                ],
            },
        )

    def test_list_first_page_has_contract_order_fields_and_next_cursor(self):
        data = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "page_size": 5},
        )
        self.assertEqual(
            [item["id"] for item in data["results"]], [6, 14, 5, 10, 4]
        )
        self.assertEqual(
            data["results"][0],
            {
                "id": 6,
                "number": "INV-2026-0006",
                "status": "open",
                "customer": {"id": 2, "name": "North_Star Ltd"},
                "total_cents": 15000,
                "paid_cents": 0,
                "refunded_cents": 0,
                "balance_cents": 15000,
                "currency": "USD",
                "issued_on": "2026-12-16",
                "due_on": "2027-01-15",
            },
        )
        self.assertIsInstance(data["next_cursor"], str)
        self.assertTrue(data["next_cursor"])
        self.assertEqual(data["page_size"], 5)
        self.assertEqual(data["workspace"], "atlas-demo")
        self.assertEqual(data["as_of"], AS_OF)

    def test_list_status_paid_filter_keeps_exact_rows(self):
        data = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "status": "paid", "page_size": 100},
        )
        self.assertEqual([item["id"] for item in data["results"]], [12, 8, 7])
        self.assertTrue(all(item["status"] == "paid" for item in data["results"]))
        self.assertIsNone(data["next_cursor"])
        self.assertEqual(data["results"][0]["balance_cents"], 15000)

    def test_list_overdue_filter_matches_summary_overdue_count(self):
        summary = request_json(self.client, ATLAS + "/summary", {"as_of": AS_OF})
        overdue = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "overdue": "true", "page_size": 100},
        )
        not_overdue = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "overdue": "false", "page_size": 100},
        )
        self.assertEqual(
            [item["id"] for item in overdue["results"]], [4, 12, 3, 2, 13, 1]
        )
        self.assertEqual(
            [item["id"] for item in not_overdue["results"]],
            [6, 14, 5, 10, 8, 11, 7, 9],
        )
        self.assertEqual(len(overdue["results"]), summary["overdue_count"])
        self.assertNotIn(9, [item["id"] for item in overdue["results"]])

    def test_empty_workspace_has_zero_summary_and_empty_list(self):
        summary = request_json(self.client, EMPTY + "/summary", {"as_of": AS_OF})
        self.assertEqual(
            summary,
            {
                "workspace": {
                    "slug": "empty-demo",
                    "name": "Empty Demo",
                    "currency": "EUR",
                },
                "as_of": AS_OF,
                "invoice_count": 0,
                "open_count": 0,
                "overdue_count": 0,
                "billed_cents": 0,
                "paid_cents": 0,
                "refunded_cents": 0,
                "outstanding_cents": 0,
                "aging": {
                    "current": 0,
                    "1_30": 0,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [],
            },
        )
        listing = request_json(
            self.client, EMPTY + "/invoices", {"as_of": AS_OF}
        )
        self.assertEqual(listing["workspace"], "empty-demo")
        self.assertEqual(listing["results"], [])
        self.assertIsNone(listing["next_cursor"])
        self.assertEqual(listing["page_size"], 20)
        self.assertEqual(oracle_list(AS_OF, status="paid")[0]["id"], 12)
