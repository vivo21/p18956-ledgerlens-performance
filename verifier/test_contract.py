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

    def test_multiple_payments_and_refunds_are_summed_exactly(self):
        summary = request_json(
            self.client, "/api/workspaces/multi-demo/summary", {"as_of": AS_OF}
        )
        self.assertEqual(
            summary,
            {
                "workspace": {
                    "slug": "multi-demo",
                    "name": "Multi Demo",
                    "currency": "JPY",
                },
                "as_of": AS_OF,
                "invoice_count": 2,
                "open_count": 2,
                "overdue_count": 1,
                "billed_cents": 110000,
                "paid_cents": 51000,
                "refunded_cents": 1800,
                "outstanding_cents": 60800,
                "aging": {
                    "current": 9300,
                    "1_30": 51500,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [
                    {"id": 6, "name": "Multi Pay Co", "outstanding_cents": 51500},
                    {"id": 7, "name": "Boundary Co", "outstanding_cents": 9300},
                ],
            },
        )
        listing = request_json(
            self.client,
            "/api/workspaces/multi-demo/invoices",
            {"as_of": AS_OF, "page_size": 100},
        )
        self.assertEqual([row["id"] for row in listing["results"]], [16, 15])
        self.assertEqual(
            listing["results"][0],
            {
                "id": 16,
                "number": "INV-MULTI-BOUNDARY",
                "status": "open",
                "customer": {"id": 7, "name": "Boundary Co"},
                "total_cents": 10000,
                "paid_cents": 1000,
                "refunded_cents": 300,
                "balance_cents": 9300,
                "currency": "JPY",
                "issued_on": "2026-12-01",
                "due_on": "2026-12-31",
            },
        )
        self.assertEqual(
            (
                listing["results"][1]["paid_cents"],
                listing["results"][1]["refunded_cents"],
                listing["results"][1]["balance_cents"],
            ),
            (50000, 1500, 51500),
        )

    def test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight(self):
        summary = request_json(
            self.client,
            "/api/workspaces/multi-demo/summary",
            {"as_of": "2027-01-01"},
        )
        self.assertEqual(
            summary,
            {
                "workspace": {
                    "slug": "multi-demo",
                    "name": "Multi Demo",
                    "currency": "JPY",
                },
                "as_of": "2027-01-01",
                "invoice_count": 2,
                "open_count": 2,
                "overdue_count": 2,
                "billed_cents": 110000,
                "paid_cents": 53000,
                "refunded_cents": 2200,
                "outstanding_cents": 59200,
                "aging": {
                    "current": 0,
                    "1_30": 59200,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [
                    {"id": 6, "name": "Multi Pay Co", "outstanding_cents": 51500},
                    {"id": 7, "name": "Boundary Co", "outstanding_cents": 7700},
                ],
            },
        )
        listing = request_json(
            self.client,
            "/api/workspaces/multi-demo/invoices",
            {"as_of": "2027-01-01", "page_size": 100},
        )
        row = listing["results"][0]
        self.assertEqual(row["id"], 16)
        self.assertEqual(
            (row["paid_cents"], row["refunded_cents"], row["balance_cents"]),
            (3000, 700, 7700),
        )

    def test_void_status_with_overdue_true_is_empty_and_false_returns_void_row(self):
        overdue = request_json(
            self.client,
            ATLAS + "/invoices",
            {
                "as_of": AS_OF,
                "status": "void",
                "overdue": "true",
                "page_size": 100,
            },
        )
        self.assertEqual(overdue["results"], [])
        self.assertIsNone(overdue["next_cursor"])
        not_overdue = request_json(
            self.client,
            ATLAS + "/invoices",
            {
                "as_of": AS_OF,
                "status": "void",
                "overdue": "false",
                "page_size": 100,
            },
        )
        self.assertEqual([row["id"] for row in not_overdue["results"]], [9])
        row = not_overdue["results"][0]
        self.assertEqual(
            (row["paid_cents"], row["refunded_cents"], row["balance_cents"]),
            (70000, 70000, 70000),
        )

    def test_top_customers_ties_break_by_customer_id_ascending(self):
        summary = request_json(
            self.client,
            "/api/workspaces/tie-demo/summary",
            {"as_of": AS_OF},
        )
        self.assertEqual(
            summary,
            {
                "workspace": {
                    "slug": "tie-demo",
                    "name": "Tie Demo",
                    "currency": "USD",
                },
                "as_of": AS_OF,
                "invoice_count": 2,
                "open_count": 2,
                "overdue_count": 2,
                "billed_cents": 100000,
                "paid_cents": 0,
                "refunded_cents": 0,
                "outstanding_cents": 100000,
                "aging": {
                    "current": 0,
                    "1_30": 100000,
                    "31_60": 0,
                    "61_plus": 0,
                },
                "top_customers": [
                    {"id": 10, "name": "Tie B", "outstanding_cents": 50000},
                    {"id": 11, "name": "Tie A", "outstanding_cents": 50000},
                ],
            },
        )
