import base64
import json
from datetime import datetime, timezone

from django.test import TestCase

from verifier.support import request_json, seed_small, walk_pages


ATLAS = "/api/workspaces/atlas-demo"
AS_OF = "2026-12-31"


class InputBoundaryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed_small()

    def assert_error(self, path, params, code, status=400):
        response = self.client.get(path, params)
        self.assertEqual(response.status_code, status)
        body = response.json()
        self.assertEqual(body["error"]["code"], code)
        self.assertIsInstance(body["error"]["message"], str)
        self.assertTrue(body["error"]["message"])

    def test_invalid_query_parameters_return_structured_400_errors(self):
        self.assert_error(
            ATLAS + "/invoices", {"status": "bogus"}, "invalid_status"
        )
        self.assert_error(
            ATLAS + "/invoices", {"overdue": "maybe"}, "invalid_overdue"
        )
        for value in ["0", "101", "abc", "1.5"]:
            self.assert_error(
                ATLAS + "/invoices",
                {"page_size": value},
                "invalid_page_size",
            )
        self.assert_error(
            ATLAS + "/invoices", {"q": "a" * 101}, "invalid_q"
        )
        self.assert_error(
            ATLAS + "/summary", {"as_of": "2026-13-01"}, "invalid_as_of"
        )
        self.assert_error(
            ATLAS + "/invoices", {"cursor": "@@not-a-cursor@@"}, "invalid_cursor"
        )

    def test_unknown_workspace_returns_structured_404_for_both_endpoints(self):
        self.assert_error(
            "/api/workspaces/missing/summary", {}, "workspace_not_found", 404
        )
        self.assert_error(
            "/api/workspaces/missing/invoices", {}, "workspace_not_found", 404
        )

    def test_page_size_boundaries_one_and_one_hundred(self):
        rows, pages = walk_pages(
            self.client, ATLAS + "/invoices", {"as_of": AS_OF}, page_size=1
        )
        self.assertEqual(len(rows), 14)
        self.assertEqual(pages, 14)
        data = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "page_size": 100},
        )
        self.assertEqual(len(data["results"]), 14)
        self.assertIsNone(data["next_cursor"])

    def test_health_endpoint_is_available(self):
        self.assertEqual(request_json(self.client, "/api/health"), {"ok": True})

    def test_query_whitespace_is_trimmed_and_length_hundred_is_accepted(self):
        blank = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "   ", "page_size": 100},
        )
        self.assertEqual(len(blank["results"]), 14)
        accepted = request_json(
            self.client,
            ATLAS + "/invoices",
            {"as_of": AS_OF, "q": "x" * 100, "page_size": 100},
        )
        self.assertEqual(accepted["results"], [])
        self.assertIsNone(accepted["next_cursor"])

    def test_cursor_rejects_malformed_versions_and_type_tokens(self):
        tokens = [
            base64.urlsafe_b64encode(b"not-json").decode("ascii").rstrip("="),
            base64.urlsafe_b64encode(json.dumps([]).encode("utf-8"))
            .decode("ascii")
            .rstrip("="),
            base64.urlsafe_b64encode(json.dumps({"v": 999999}).encode("utf-8"))
            .decode("ascii")
            .rstrip("="),
            base64.urlsafe_b64encode(
                json.dumps(
                    {
                        "v": 2,
                        "after": ["bad-date", 1],
                        "filters": [None, None, "", "2026-12-31"],
                    }
                ).encode("utf-8")
            )
            .decode("ascii")
            .rstrip("="),
            base64.urlsafe_b64encode(
                json.dumps(
                    {
                        "v": "alt1",
                        "due": "bad-date",
                        "id": 1,
                        "fp": "0123456789abcdef",
                    }
                ).encode("utf-8")
            )
            .decode("ascii")
            .rstrip("="),
        ]
        for token in tokens:
            response = self.client.get(
                ATLAS + "/invoices",
                {"as_of": AS_OF, "cursor": token},
            )
            self.assertEqual(response.status_code, 400, token[:60])
            self.assertEqual(response.json()["error"]["code"], "invalid_cursor")

    def test_default_as_of_uses_current_utc_date(self):
        before = datetime.now(timezone.utc).date().isoformat()
        summary = request_json(self.client, ATLAS + "/summary")
        listing = request_json(
            self.client,
            ATLAS + "/invoices",
            {"page_size": 1},
        )
        after = datetime.now(timezone.utc).date().isoformat()
        allowed = {before, after}
        self.assertIn(summary["as_of"], allowed)
        self.assertIn(listing["as_of"], allowed)
