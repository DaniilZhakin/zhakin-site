"""Static regression tests for monitoring coverage of the public trade page."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TRADE_PATH = "/international-trading-group.html"
TRADE_URL = "https://xn--80alhhq.xn--p1ai" + TRADE_PATH


class TradePageMonitoringCoverageTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_01_seo_monitoring_includes_trade_page(self):
        source = self.read(".github/workflows/seo-monitoring.yml")
        self.assertIn(TRADE_PATH, source)

    def test_02_seo_trend_intelligence_includes_trade_page(self):
        source = self.read(".github/workflows/seo-trend-intelligence.yml")
        self.assertIn(TRADE_PATH, source)

    def test_03_recovery_verification_includes_trade_page(self):
        source = self.read("intelligence/seo-recovery-verification.py")
        self.assertIn(TRADE_PATH, source)

    def test_04_robots_audit_includes_trade_page_in_sitemap_gate(self):
        source = self.read(".github/workflows/seo-robots-audit.yml")
        self.assertIn(TRADE_PATH, source)

    def test_05_robots_audit_checks_trade_page_canonical(self):
        source = self.read(".github/workflows/seo-robots-audit.yml")
        self.assertIn("international-trading-group.html publications/*.html", source)

    def test_06_robots_audit_checks_trade_page_brand_graph(self):
        source = self.read(".github/workflows/seo-robots-audit.yml")
        self.assertIn("international-trading-group.html; then", source)
        self.assertIn("#website", source)
        self.assertIn("#zhakin-team", source)

    def test_07_trade_page_is_in_sitemap(self):
        self.assertIn(TRADE_URL, self.read("sitemap.xml"))

    def test_08_trade_page_has_self_canonical(self):
        html = self.read("international-trading-group.html")
        self.assertIn(f'<link rel="canonical" href="{TRADE_URL}">', html)

    def test_09_trade_page_has_webpage_jsonld_and_brand_link(self):
        html = self.read("international-trading-group.html")
        self.assertIn('"@type":"WebPage"', html)
        self.assertIn('#website', html)
        self.assertIn('#zhakin-team', html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
