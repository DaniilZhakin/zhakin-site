import importlib.util
import unittest
from unittest.mock import patch
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[2] / "scripts" / "ops" / "autonomous_site_audit.py"
spec = importlib.util.spec_from_file_location("autonomous_site_audit", MODULE_PATH)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class AutonomousSiteAuditTests(unittest.TestCase):
    def test_normalized_url_ignores_query_fragment_and_trailing_slash(self):
        self.assertEqual(
            audit.normalized_url("https://example.com/page/?utm_source=x#top"),
            "https://example.com/page",
        )

    def test_normalized_url_preserves_root(self):
        self.assertEqual(audit.normalized_url("https://example.com"), "https://example.com/")

    def test_parser_detects_canonical_jsonld_and_noindex(self):
        parser = audit.SignalParser()
        parser.feed("""
            <html><head>
              <link rel="canonical" href="https://example.com/page">
              <script type="application/ld+json">{}</script>
              <meta name="robots" content="noindex,follow">
            </head></html>
        """)
        self.assertEqual(parser.canonical, "https://example.com/page")
        self.assertTrue(parser.json_ld)
        self.assertTrue(parser.noindex)

    def test_parser_does_not_infer_signals_that_are_absent(self):
        parser = audit.SignalParser()
        parser.feed("<html><head><title>Test</title></head></html>")
        self.assertIsNone(parser.canonical)
        self.assertFalse(parser.json_ld)
        self.assertFalse(parser.noindex)

    def test_json_ld_is_recommended_only_for_selected_routes(self):
        self.assertTrue(audit.json_ld_is_recommended("https://example.com/centers/"))
        self.assertTrue(audit.json_ld_is_recommended("https://example.com/centers"))
        self.assertTrue(
            audit.json_ld_is_recommended(
                "https://example.com/centers/analytical/monitoring.html"
            )
        )
        self.assertTrue(
            audit.json_ld_is_recommended("https://example.com/centers/asset-valuation/")
        )
        self.assertFalse(audit.json_ld_is_recommended("https://example.com/wallet.html"))
        self.assertFalse(audit.json_ld_is_recommended("https://example.com/legal.html"))

    def test_missing_json_ld_warns_on_recommended_route(self):
        response = {
            "status_code": 200,
            "headers": {},
            "body": '<link rel="canonical" href="https://example.com/centers/">',
            "response_time_ms": 120,
            "error": None,
        }
        with patch.object(audit, "fetch", return_value=response):
            result = audit.check_page("https://example.com/centers/")
        self.assertEqual(result["status"], "warning")
        self.assertIn("JSON-LD missing (recommended for this route)", result["detail"])

    def test_missing_json_ld_is_not_a_warning_on_optional_route(self):
        response = {
            "status_code": 200,
            "headers": {},
            "body": '<link rel="canonical" href="https://example.com/wallet.html">',
            "response_time_ms": 120,
            "error": None,
        }
        with patch.object(audit, "fetch", return_value=response):
            result = audit.check_page("https://example.com/wallet.html")
        self.assertEqual(result["status"], "ok")
        self.assertNotIn("JSON-LD", result["detail"])


if __name__ == "__main__":
    unittest.main()
