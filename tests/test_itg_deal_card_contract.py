"""Structural checks for the ITG deal-card design contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "docs/international-trading-group/schemas/deal-card.schema.json"
SPEC = ROOT / "docs/international-trading-group/deal-card-specification.md"


class ITGDealCardContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.spec = SPEC.read_text(encoding="utf-8")

    def test_schema_is_draft_2020_12_and_closed_to_unknown_root_fields(self):
        self.assertEqual(self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(self.schema["additionalProperties"])

    def test_required_identity_fields_are_present(self):
        required = self.schema["required"]
        for field in ("request_id", "deal_id", "deal_version_id", "deal_version_no",
                      "record_status", "owner_id", "parties", "product",
                      "commercial_terms", "geography", "gates", "evidence_refs"):
            self.assertIn(field, required)

    def test_eight_gates_and_deal_version_binding_are_explicit(self):
        gate = self.schema["$defs"]["gate"]
        self.assertEqual(gate["properties"]["gate_id"]["enum"], list("ABCDEFGH"))
        self.assertIn("deal_version_id", gate["required"])

    def test_geography_restrictions_are_scoped_to_deal_version(self):
        self.assertEqual(
            self.schema["$defs"]["geography"]["properties"]["restriction_scope"]["const"],
            "DEAL_VERSION_ONLY"
        )
        self.assertIn("never become a global country-list exclusion", self.spec)

    def test_restricted_payment_material_is_reference_only(self):
        payment = self.schema["$defs"]["paymentFlow"]["properties"]
        self.assertIn("bank_review_ref", payment)
        self.assertNotIn("account_number", payment)
        self.assertNotIn("bank_statement", payment)

    def test_missing_economic_values_can_remain_null(self):
        self.assertIn("null", self.schema["$defs"]["economics"]["properties"]["inputs"]["items"]["properties"]["value"]["type"])
        self.assertIn("never zero", self.spec)

    def test_report_package_binding_is_consistent_with_immutable_version(self):
        binding = self.schema["$defs"]["reportBinding"]
        for field in ("package_id", "package_revision", "deal_version_id",
                      "snapshot_hash", "evidence_set_hash", "evidence_cutoff_at"):
            self.assertIn(field, binding["required"])

    def test_spec_covers_all_thirteen_card_sections(self):
        for section in ("### A.", "### B.", "### C.", "### D.", "### E.",
                        "### F.", "### G.", "### H.", "### I.", "### J.",
                        "### K.", "### L.", "### M."):
            self.assertIn(section, self.spec)


if __name__ == "__main__":
    unittest.main(verbosity=2)
