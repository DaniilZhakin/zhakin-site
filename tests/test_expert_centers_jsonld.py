import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://xn--80alhhq.xn--p1ai"


class ExpertCentersJsonLdTests(unittest.TestCase):
    def schema_for(self, path):
        html = (ROOT / path).read_text(encoding="utf-8")
        matches = re.findall(
            r'<script\\s+type=["\\\']application/ld\\+json["\\\']>(.*?)</script>',
            html,
            flags=re.I | re.S,
        )
        self.assertEqual(len(matches), 1, f"{path} must contain exactly one JSON-LD block")
        return json.loads(matches[0])

    def test_expert_centers_index_is_a_collection_page(self):
        schema = self.schema_for("centers/index.html")
        self.assertEqual(schema["@type"], "CollectionPage")
        self.assertEqual(schema["url"], SITE + "/centers/")
        items = schema["mainEntity"]["itemListElement"]
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["item"]["url"], SITE + "/centers/asset-valuation/")
        self.assertEqual(items[1]["item"]["url"], SITE + "/centers/analytical/")

    def test_analytical_monitoring_is_described_as_webpage(self):
        schema = self.schema_for("centers/analytical/monitoring.html")
        self.assertEqual(schema["@type"], "WebPage")
        self.assertEqual(schema["url"], SITE + "/centers/analytical/monitoring.html")
        self.assertEqual(schema["inLanguage"], "ru-RU")
        self.assertEqual(len(schema["about"]), 3)

    def test_asset_valuation_schema_does_not_imply_regulated_service(self):
        schema = self.schema_for("centers/asset-valuation/index.html")
        self.assertEqual(schema["@type"], "WebPage")
        self.assertEqual(schema["url"], SITE + "/centers/asset-valuation/")
        self.assertNotIn("FinancialService", schema.values())
        self.assertNotIn("ProfessionalService", schema.values())
        self.assertIn("предварительный", schema["description"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
