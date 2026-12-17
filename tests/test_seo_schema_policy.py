import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from intelligence.seo_schema_policy import classify_jsonld_routes, is_jsonld_recommended, is_jsonld_regression
from intelligence.seo_health import calculate_health


class SeoSchemaPolicyTests(unittest.TestCase):
    def test_only_three_selected_routes_are_recommended(self):
        self.assertTrue(is_jsonld_recommended("https://example.com/centers/"))
        self.assertTrue(is_jsonld_recommended("https://example.com/centers"))
        self.assertTrue(is_jsonld_recommended("https://example.com/centers/analytical/monitoring.html"))
        self.assertTrue(is_jsonld_recommended("https://example.com/centers/asset-valuation/"))
        self.assertFalse(is_jsonld_recommended("https://example.com/wallet.html"))
        self.assertFalse(is_jsonld_recommended("https://example.com/legal.html"))
        self.assertFalse(is_jsonld_recommended("https://example.com/privacy.html"))

    def test_missing_schema_is_classified_by_route_purpose(self):
        result = classify_jsonld_routes([
            ("https://example.com/centers/", False),
            ("https://example.com/wallet.html", False),
            ("https://example.com/legal.html", True),
        ])
        self.assertEqual(result["recommended_missing_pages"], ["https://example.com/centers/"])
        self.assertEqual(result["optional_missing_pages"], ["https://example.com/wallet.html"])

    def test_schema_addition_is_not_a_regression(self):
        route = "https://example.com/centers/"
        self.assertFalse(is_jsonld_regression(route, False, True))
        self.assertTrue(is_jsonld_regression(route, True, False))
        self.assertFalse(is_jsonld_regression("https://example.com/wallet.html", True, False))

    def test_optional_jsonld_does_not_reduce_health_score(self):
        signals = {
            "required_pages": 68,
            "robots_ok": True,
            "sitemap_coverage": True,
            "available_pages": 68,
            "canonical_ok_pages": 68,
            "noindex_pages": 0,
            "avg_response_time_ms": 113.9,
            "jsonld_pages": 61,
            "jsonld_recommended_pages": 0,
        }
        self.assertEqual(calculate_health(signals), (100.0, "healthy"))

    def test_availability_and_canonical_still_affect_health_score(self):
        signals = {
            "required_pages": 10,
            "robots_ok": True,
            "sitemap_coverage": True,
            "available_pages": 9,
            "canonical_ok_pages": 9,
            "noindex_pages": 0,
            "avg_response_time_ms": 400,
        }
        score, grade = calculate_health(signals)
        self.assertEqual(score, 95.5)
        self.assertEqual(grade, "healthy")


if __name__ == "__main__":
    unittest.main()
