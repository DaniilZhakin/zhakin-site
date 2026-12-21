"""Structural checks for the ITG deal-card design contract."""
import importlib.util
import json
import unittest

from jsonschema import Draft202012Validator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_package_manifest(manifest, schema):
    """Apply JSON Schema plus cross-item identity invariants."""
    errors = list(Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER).iter_errors(manifest))
    artifact_ids = [item["artifact_id"] for item in manifest.get("artifacts", [])]
    if len(artifact_ids) != len(set(artifact_ids)):
        errors.append(ValueError("artifact_id values must be unique within a package"))
    template_versions = manifest.get("template_versions", {})
    expected_versions = {
        "ANALYTICAL_REPORT": template_versions.get("analytical_report"),
        "ZHAKIN_TEAM_CONCLUSION": template_versions.get("written_conclusion"),
    }
    for artifact in manifest.get("artifacts", []):
        expected = expected_versions.get(artifact.get("artifact_type"))
        if expected is not None and artifact.get("template_version") != expected:
            errors.append(ValueError("artifact template_version must match its package-level template binding"))
    return errors
SCHEMA = ROOT / "docs/international-trading-group/schemas/deal-card.schema.json"
SPEC = ROOT / "docs/international-trading-group/deal-card-specification.md"
CROSSWALK = ROOT / "docs/international-trading-group/deal-card-data-model-crosswalk.md"
PACKAGE_SCHEMA = ROOT / "docs/international-trading-group/schemas/report-package-manifest.schema.json"
PACKAGE_CONTRACT = ROOT / "docs/international-trading-group/report-package-generation-contract.md"
VALIDATOR_PATH = ROOT / "scripts/itg_validate_report_package.py"
_VALIDATOR_SPEC = importlib.util.spec_from_file_location("itg_validate_report_package", VALIDATOR_PATH)
ITG_VALIDATOR = importlib.util.module_from_spec(_VALIDATOR_SPEC)
_VALIDATOR_SPEC.loader.exec_module(ITG_VALIDATOR)


class ITGDealCardContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.spec = SPEC.read_text(encoding="utf-8")
        cls.crosswalk = CROSSWALK.read_text(encoding="utf-8")
        cls.package_schema = json.loads(PACKAGE_SCHEMA.read_text(encoding="utf-8"))
        cls.package_contract = PACKAGE_CONTRACT.read_text(encoding="utf-8")

    def test_schema_passes_draft_2020_12_meta_validation(self):
        Draft202012Validator.check_schema(self.schema)

    def test_schema_is_draft_2020_12_and_closed_to_unknown_root_fields(self):
        self.assertEqual(self.schema["properties"]["schema_version"]["const"], "ITG-DEAL-CARD-001/0.2")
        self.assertEqual(self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(self.schema["additionalProperties"])

    def test_required_identity_and_intake_fields_are_present(self):
        required = self.schema["required"]
        for field in ("request_id", "deal_id", "deal_version_id", "deal_version_no",
                      "record_status", "owner_id", "created_by", "intake", "parties",
                      "product", "commercial_terms", "geography", "gates", "evidence_refs"):
            self.assertIn(field, required)
        intake = self.schema["properties"]["intake"]
        self.assertFalse(intake["additionalProperties"])
        for field in ("source_channel", "received_at", "request_type",
                      "completeness_status", "assigned_owner"):
            self.assertIn(field, intake["required"])

    def test_eight_gates_and_deal_version_binding_are_explicit(self):
        gate = self.schema["$defs"]["gate"]
        self.assertEqual(gate["properties"]["gate_id"]["enum"], list("ABCDEFGH"))
        self.assertIn("deal_version_id", gate["required"])

    def test_geography_restrictions_are_scoped_to_deal_version(self):
        geo = self.schema["$defs"]["geography"]["properties"]
        self.assertEqual(geo["restriction_scope"]["const"], "DEAL_VERSION_ONLY")
        for field in ("carriers", "terminals", "vessels", "insurers", "service_providers"):
            self.assertIn(field, geo)
        self.assertIn("never become a global country-list exclusion", self.spec)

    def test_restricted_payment_material_is_reference_only(self):
        payment = self.schema["$defs"]["paymentFlow"]["properties"]
        self.assertIn("bank_review_ref", payment)
        self.assertNotIn("account_number", payment)
        self.assertNotIn("bank_statement", payment)

    def test_missing_economic_values_can_remain_null(self):
        value = self.schema["$defs"]["economics"]["properties"]["inputs"]["items"]["properties"]["value"]
        self.assertIn("null", value["type"])
        self.assertIn("never zero", self.spec)

    def test_report_package_binding_is_consistent_with_immutable_version(self):
        binding = self.schema["$defs"]["reportBinding"]
        for field in ("package_id", "package_revision", "deal_version_id",
                      "snapshot_hash", "evidence_set_hash", "evidence_cutoff_at",
                      "report_standard_version", "analytical_report_template_version",
                      "written_conclusion_template_version"):
            self.assertIn(field, binding["required"])



    def test_manifest_schema_enforces_exactly_two_artifact_types(self):
        Draft202012Validator.check_schema(self.package_schema)
        artifacts = self.package_schema["properties"]["artifacts"]
        self.assertEqual((artifacts["minItems"], artifacts["maxItems"]), (2, 2))
        self.assertEqual(artifacts["maxContains"], 1)
        self.assertEqual(artifacts["allOf"][0]["minContains"], 1)
        self.assertEqual(artifacts["allOf"][0]["maxContains"], 1)

    def test_report_package_manifest_schema_is_valid_and_example_conforms(self):
        Draft202012Validator.check_schema(self.package_schema)
        example = self.package_contract.split("```json", 1)[1].split("```", 1)[0]
        manifest = json.loads(example)
        Draft202012Validator(self.package_schema, format_checker=Draft202012Validator.FORMAT_CHECKER).validate(manifest)

    def test_report_package_requires_two_independent_template_versions(self):
        template_versions = self.package_schema["properties"]["template_versions"]
        self.assertEqual(set(template_versions["required"]), {"analytical_report", "written_conclusion"})
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        del manifest["template_versions"]["written_conclusion"]
        self.assertTrue(list(Draft202012Validator(self.package_schema).iter_errors(manifest)))

    def test_report_package_manifest_rejects_unknown_fields_and_invalid_qa_status(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["unapproved_extra"] = "must fail"
        self.assertTrue(list(Draft202012Validator(self.package_schema).iter_errors(manifest)))
        del manifest["unapproved_extra"]
        manifest["qa"]["render_review"] = "ASSUMED_PASS"
        self.assertTrue(list(Draft202012Validator(self.package_schema).iter_errors(manifest)))


    def test_report_package_contains_exactly_one_of_each_pdf_artifact(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        Draft202012Validator(self.package_schema).validate(manifest)
        self.assertEqual(
            {item["artifact_type"] for item in manifest["artifacts"]},
            {"ANALYTICAL_REPORT", "ZHAKIN_TEAM_CONCLUSION"},
        )
        manifest["artifacts"].pop()
        self.assertTrue(list(Draft202012Validator(self.package_schema).iter_errors(manifest)))
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["artifacts"][1]["artifact_type"] = "ANALYTICAL_REPORT"
        self.assertTrue(list(Draft202012Validator(self.package_schema).iter_errors(manifest)))


    def test_artifact_template_versions_match_package_level_bindings(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["artifacts"][0]["template_version"] = "stale-template/0.9"
        self.assertTrue(validate_package_manifest(manifest, self.package_schema))

    def test_report_package_rejects_duplicate_artifact_ids(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["artifacts"][1]["artifact_id"] = manifest["artifacts"][0]["artifact_id"]
        # JSON Schema cannot express uniqueness of one selected property across array items.
        self.assertTrue(validate_package_manifest(manifest, self.package_schema))

    def test_card_fields_map_to_canonical_data_model(self):
        for token in ("TradeRequest", "Counterparty", "ProductSpecification",
                      "DealVersion", "DealParty", "Route", "DealRestriction",
                      "Evidence", "GateDecision", "FinancialModel", "Approval",
                      "AnalyticalReport", "Conclusion", "AuditEvent"):
            self.assertIn(token, self.crosswalk)

    def test_spec_covers_all_thirteen_card_sections(self):
        for section in ("### A.", "### B.", "### C.", "### D.", "### E.",
                        "### F.", "### G.", "### H.", "### I.", "### J.",
                        "### K.", "### L.", "### M."):
            self.assertIn(section, self.spec)


    def test_deal_card_lifecycle_starts_after_request_qualification(self):
        statuses = self.schema["properties"]["record_status"]["enum"]
        self.assertEqual(statuses, ["QUALIFIED", "ON_HOLD", "DECLINED", "ACTIVE_REVIEW", "CLOSED"])
        self.assertNotIn("INTAKE", statuses)
        self.assertNotIn("INCOMPLETE", statuses)
        self.assertNotIn("QUALIFICATION", statuses)
        self.assertIn("TradeRequest lifecycle", self.spec)
        self.assertIn("only after a TradeRequest passes", self.spec)


    def test_package_validator_accepts_contract_example_without_claiming_release(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        self.assertEqual(ITG_VALIDATOR.validate_manifest(manifest, self.package_schema), [])

    def test_package_validator_blocks_final_when_any_qa_check_is_not_pass(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["package_status"] = "FINAL"
        manifest["qa"] = {key: "PASS" for key in ITG_VALIDATOR.QA_FIELDS}
        manifest["qa"]["render_review"] = "NOT_RUN"
        errors = ITG_VALIDATOR.validate_manifest(manifest, self.package_schema)
        self.assertTrue(any("release blocked" in error for error in errors))

    def test_package_validator_requires_approved_status_and_all_qa_for_release_readiness(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["qa"] = {key: "PASS" for key in ITG_VALIDATOR.QA_FIELDS}
        errors = ITG_VALIDATOR.validate_manifest(
            manifest, self.package_schema, require_final_ready=True
        )
        self.assertTrue(any("package_status must be APPROVED_FOR_ISSUE" in error for error in errors))
        manifest["package_status"] = "APPROVED_FOR_ISSUE"
        self.assertEqual(
            ITG_VALIDATOR.validate_manifest(
                manifest, self.package_schema, require_final_ready=True
            ),
            [],
        )

    def test_package_validator_rejects_path_traversal_and_duplicate_evidence_versions(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["artifacts"][0]["storage_ref"] = "private://bucket/../outside.pdf"
        manifest["evidence_binding"]["evidence_refs"].append(
            dict(manifest["evidence_binding"]["evidence_refs"][0])
        )
        errors = ITG_VALIDATOR.validate_manifest(manifest, self.package_schema)
        self.assertTrue(any("path traversal" in error for error in errors))
        self.assertTrue(any("evidence_id/version pairs must be unique" in error for error in errors))

    def test_package_validator_rejects_future_evidence_cutoff_and_local_storage_path(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["evidence_binding"]["evidence_cutoff_at"] = "2026-12-19T13:00:00Z"
        manifest["created_at"] = "2026-12-19T12:00:00Z"
        manifest["artifacts"][0]["storage_ref"] = "/tmp/report.pdf"
        errors = ITG_VALIDATOR.validate_manifest(manifest, self.package_schema)
        self.assertTrue(any("must not be later than created_at" in error for error in errors))
        self.assertTrue(any("opaque storage reference" in error for error in errors))


    def test_package_validator_reports_malformed_nested_types_without_crashing(self):
        manifest = json.loads(self.package_contract.split("```json", 1)[1].split("```", 1)[0])
        manifest["artifacts"][0]["artifact_type"] = ["unexpected"]
        manifest["evidence_binding"]["evidence_refs"][0]["evidence_id"] = ["unexpected"]
        errors = ITG_VALIDATOR.validate_manifest(manifest, self.package_schema)
        self.assertTrue(errors)
        self.assertTrue(any("artifact_type" in error or "evidence_id" in error for error in errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
