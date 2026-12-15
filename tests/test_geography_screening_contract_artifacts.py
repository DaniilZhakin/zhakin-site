"""Structural checks for draft geography API/schema/fixture artifacts.

These checks validate documentation artifacts only. They do not validate a deployed API
or replace OpenAPI/JSON Schema tooling, backend integration, or security acceptance.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "international-trading-group"


def load_json(relative_path):
    return json.loads((DOCS / relative_path).read_text(encoding="utf-8"))


class GeographyContractArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = load_json("schemas/deal-snapshot.schema.json")
        cls.binding = load_json("schemas/clearance-binding.schema.json")
        cls.fixtures = load_json("fixtures/geography-screening-contract-fixtures.json")
        cls.openapi = (DOCS / "openapi" / "geography-screening.openapi.yaml").read_text(encoding="utf-8")

    def test_001_json_artifacts_parse_and_declare_draft_2020_12(self):
        for artifact in (self.snapshot, self.binding):
            self.assertEqual(artifact["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertEqual(artifact["type"], "object")
            self.assertFalse(artifact["additionalProperties"])

    def test_002_snapshot_schema_requires_deal_version_and_scoped_exclusions(self):
        required = set(self.snapshot["required"])
        self.assertTrue({"deal_id", "deal_version_id", "deal_version_no", "deal_exclusions", "snapshot_hash"} <= required)
        exclusion = self.snapshot["$defs"]["exclusion"]
        self.assertEqual(exclusion["properties"]["scope"]["const"], "THIS_DEAL_VERSION")

    def test_003_clearance_binding_contains_deal_identity_and_policy_evidence_versions(self):
        required = set(self.binding["required"])
        self.assertTrue({
            "deal_id", "deal_version_id", "snapshot_hash", "policy_version",
            "policy_bundle_hash", "iso_reference_version", "alias_registry_version",
            "evidence_set_hash", "engine_version", "status", "decision_hash"
        } <= required)

    def test_004_fixtures_are_synthetic_and_have_unique_ids(self):
        fixtures = self.fixtures["fixtures"]
        ids = [fixture["id"] for fixture in fixtures]
        self.assertGreaterEqual(len(fixtures), 7)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(item["id"].startswith("FIX-") for item in fixtures))

    def test_005_deal_exclusion_fixture_is_local_and_does_not_mutate_registry(self):
        fixture = next(item for item in self.fixtures["fixtures"] if item["id"] == "FIX-001")
        self.assertEqual(fixture["deal_snapshot"]["deal_exclusions"][0]["scope"], "THIS_DEAL_VERSION")
        self.assertFalse(fixture["expected"]["global_registry_mutation"])
        self.assertFalse(fixture["expected"]["other_deals_affected"])

    def test_006_iran_without_deal_exclusion_is_not_globally_blocked(self):
        fixture = next(item for item in self.fixtures["fixtures"] if item["id"] == "FIX-002")
        self.assertEqual(fixture["deal_snapshot"]["deal_exclusions"], [])
        self.assertEqual(fixture["expected"]["registry_resolves_to"], "IR")
        self.assertIn("POLICY_EVALUATION_REQUIRED", fixture["expected"]["screening_status"])

    def test_007_browser_override_fixture_is_rejected(self):
        fixture = next(item for item in self.fixtures["fixtures"] if item["id"] == "FIX-004")
        self.assertEqual(fixture["expected"]["http_status"], 400)
        self.assertFalse(fixture["expected"]["screening_created"])

    def test_008_cross_deal_clearance_replay_is_invalid(self):
        fixture = next(item for item in self.fixtures["fixtures"] if item["id"] == "FIX-005")
        self.assertNotEqual(fixture["stored_binding"]["deal_id"], fixture["validation_path"]["deal_id"])
        self.assertFalse(fixture["expected"]["valid"])

    def test_009_openapi_declares_required_version_and_endpoints(self):
        self.assertIn("openapi: 3.1.0", self.openapi)
        self.assertIn("/internal/v1/deals/{deal_id}/versions/{deal_version_id}/geography-screenings:", self.openapi)
        self.assertIn("/internal/v1/geography-screenings/{screening_id}:", self.openapi)
        self.assertIn("/internal/v1/deals/{deal_id}/versions/{deal_version_id}/geography-clearance/validate:", self.openapi)

    def test_010_openapi_marks_client_request_as_closed_schema(self):
        self.assertIn("ScreeningCreateRequest:", self.openapi)
        self.assertIn("additionalProperties: false", self.openapi)
        self.assertIn("BACKEND NOT IMPLEMENTED", self.openapi)
        self.assertIn("'202':", self.openapi)


if __name__ == "__main__":
    unittest.main()
