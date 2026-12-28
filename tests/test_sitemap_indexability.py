"""Regression tests for sitemap/indexability alignment and complete SEO coverage."""
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://xn--80alhhq.xn--p1ai"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
INTENTIONALLY_NON_INDEXABLE = {
    "/office.html": "noindex,follow",
    "/centers/analytical/asset-dashboard.html": "noindex,follow",
    "/prototypes/itg-control-center/index.html": "noindex,nofollow,noarchive",
}


class SitemapIndexabilityTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_sitemap_is_unique_and_contains_only_same_host_urls(self):
        root = ET.fromstring(self.read("sitemap.xml"))
        urls = [node.text for node in root.findall(".//sm:loc", NS)]
        self.assertTrue(urls)
        self.assertEqual(len(urls), len(set(urls)))
        self.assertTrue(all(url == SITE + "/" or url.startswith(SITE + "/") for url in urls))

    def test_internal_workspaces_are_not_in_sitemap(self):
        root = ET.fromstring(self.read("sitemap.xml"))
        urls = {node.text for node in root.findall(".//sm:loc", NS)}
        for path in INTENTIONALLY_NON_INDEXABLE:
            self.assertNotIn(SITE + path, urls)

    def test_internal_workspaces_explicitly_declare_expected_noindex_policy(self):
        for path, directive in INTENTIONALLY_NON_INDEXABLE.items():
            html = self.read(path.lstrip("/"))
            self.assertIn(f'<meta name="robots" content="{directive}">', html)

    def test_production_monitoring_checks_every_sitemap_url(self):
        self.assertIn("pages = sorted(set(urls))", self.read(".github/workflows/seo-monitoring.yml"))

    def test_trend_monitoring_checks_every_sitemap_url(self):
        self.assertIn("required = sorted({u.replace(site, '', 1)", self.read(".github/workflows/seo-trend-intelligence.yml"))

    def test_intelligence_map_has_self_canonical_and_webpage_schema(self):
        html = self.read("intelligence-map.html")
        self.assertIn('<link rel="canonical" href="' + SITE + '/intelligence-map.html">', html)
        self.assertIn('"@type":"WebPage"', html)

    def test_jsonld_is_a_warning_not_an_indexability_failure(self):
        source = self.read(".github/workflows/seo-monitoring.yml")
        self.assertIn("structured data coverage", source)
        self.assertIn("'warning'", source)

    def test_recovery_verification_does_not_require_optional_jsonld_for_indexability(self):
        source = self.read("intelligence/seo-recovery-verification.py")
        self.assertIn("ok = bool(html and canonical_ok and not noindex)", source)
        self.assertIn("'structured data coverage'", source)
        self.assertIn("'JSON-LD is advisory; only selected expert-center routes are recommended.", source)
        self.assertIn("'optional_missing_pages'", source)

    def test_recovery_verification_checks_every_sitemap_url(self):
        self.assertIn("required = sorted({url.replace(SITE, '', 1)", self.read("intelligence/seo-recovery-verification.py"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
