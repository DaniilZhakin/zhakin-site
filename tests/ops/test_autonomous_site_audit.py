import importlib.util
import unittest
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


if __name__ == "__main__":
    unittest.main()
