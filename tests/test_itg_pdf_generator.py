"""Integration tests for the ITG two-PDF generator and A4 output contract."""
import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys_path = str(ROOT / "scripts")
import sys
if sys_path not in sys.path:
    sys.path.insert(0, sys_path)

import itg_generate_report_package as generator

CONTRACT = ROOT / "docs/international-trading-group/report-package-generation-contract.md"
SCHEMA_PATH = ROOT / "docs/international-trading-group/schemas/report-package-manifest.schema.json"


def example_manifest():
    contract = CONTRACT.read_text(encoding="utf-8")
    return json.loads(contract.split("```json", 1)[1].split("```", 1)[0])


def filled_payload():
    documents = {}
    for artifact_type, spec in generator.TEMPLATES.items():
        tokens = generator.placeholder_tokens(spec["file"])
        auto = (
            {0, 1, 2, 3, 4, 5, 6, 7, 12, len(tokens) - 2, len(tokens) - 1}
            if artifact_type == "ANALYTICAL_REPORT"
            else set(range(8))
        )
        documents[artifact_type] = {
            "template_file": spec["file"].name,
            "template_version_key": spec["version_key"],
            "values": [
                {"placeholder": token, "value": None if i in auto else "NOT PROVIDED"}
                for i, token in enumerate(tokens)
            ],
        }
    return {"payload_schema": "ITG-REPORT-CONTENT/1.0", "documents": documents}


class ITGPDFGeneratorTests(unittest.TestCase):
    def test_scaffold_is_template_pinned_and_marks_metadata_as_manifest_derived(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "content.json"
            generator.scaffold_payload(target)
            payload = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(payload["payload_schema"], "ITG-REPORT-CONTENT/1.0")
            for artifact_type, spec in generator.TEMPLATES.items():
                entries = payload["documents"][artifact_type]["values"]
                self.assertEqual(len(entries), len(generator.placeholder_tokens(spec["file"])))
                self.assertEqual(payload["documents"][artifact_type]["template_file"], spec["file"].name)
                self.assertTrue(any(item["value"] == "NOT PROVIDED" for item in entries))
            with self.assertRaises(FileExistsError):
                generator.scaffold_payload(target)

    def test_render_html_escapes_untrusted_content_and_overrides_manifest_bindings(self):
        manifest = example_manifest()
        payload = filled_payload()
        entries = payload["documents"]["ANALYTICAL_REPORT"]["values"]
        entries[0]["value"] = "forged-report-id"
        entries[18]["value"] = "<script>alert(1)</script>"
        rendered = generator.render_html(manifest, payload, "ANALYTICAL_REPORT")
        self.assertIn(manifest["artifacts"][0]["artifact_id"], rendered)
        self.assertNotIn("forged-report-id", rendered)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", rendered)
        self.assertNotIn("<script>alert(1)</script>", rendered)

    def test_generator_creates_two_distinct_valid_a4_pdfs_and_hashed_manifest(self):
        manifest = example_manifest()
        payload = filled_payload()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_path = root / "manifest.json"
            payload_path = root / "payload.json"
            output = root / "package-output"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            payload_path.write_text(json.dumps(payload), encoding="utf-8")

            summary = generator.generate(manifest_path, payload_path, output)

            report = output / "analytical-report.pdf"
            conclusion = output / "zhakin-team-conclusion.pdf"
            self.assertTrue(report.is_file())
            self.assertTrue(conclusion.is_file())
            self.assertNotEqual(report.read_bytes(), conclusion.read_bytes())
            self.assertGreater(summary["artifacts"][0]["pages"], 0)
            self.assertGreater(summary["artifacts"][1]["pages"], 0)
            self.assertFalse(summary["release_issued"])
            self.assertEqual(summary["package_status"], "DRAFT")

            output_manifest = json.loads((output / "package-manifest.json").read_text(encoding="utf-8"))
            self.assertRegex(output_manifest["manifest_hash"], r"^sha256:[0-9a-f]{64}$")
            hash_input = {key: value for key, value in output_manifest.items() if key != "manifest_hash"}
            self.assertEqual(
                output_manifest["manifest_hash"],
                generator.sha256_prefixed(generator.canonical_json_bytes(hash_input)),
            )
            self.assertEqual(output_manifest["deal_binding"], manifest["deal_binding"])
            self.assertEqual(output_manifest["evidence_binding"], manifest["evidence_binding"])
            self.assertEqual(
                {a["storage_ref"] for a in output_manifest["artifacts"]},
                {"analytical-report.pdf", "zhakin-team-conclusion.pdf"},
            )
            for artifact in output_manifest["artifacts"]:
                pdf_bytes = (output / artifact["storage_ref"]).read_bytes()
                self.assertEqual(
                    artifact["content_hash"],
                    generator.sha256_prefixed(pdf_bytes),
                )
                self.assertRegex(artifact["content_hash"], r"^sha256:[0-9a-f]{64}$")
            # Confirm every generated page uses A4 dimensions and both outputs expose shared bindings.
            extracted_by_file = {}
            for filename in ("analytical-report.pdf", "zhakin-team-conclusion.pdf"):
                reader = PdfReader(str(output / filename))
                self.assertTrue(reader.pages)
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
                extracted_by_file[filename] = text
                self.assertIn(manifest["package_id"], text)
                self.assertIn(manifest["deal_binding"]["deal_id"], text)
                for page in reader.pages:
                    self.assertAlmostEqual(float(page.mediabox.width), 595.276, delta=2)
                    self.assertAlmostEqual(float(page.mediabox.height), 841.890, delta=2)
            self.assertIn("18.12.2026", extracted_by_file["analytical-report.pdf"])
            self.assertIn(
                manifest["evidence_binding"]["evidence_cutoff_at"],
                extracted_by_file["zhakin-team-conclusion.pdf"],
            )

    def test_generator_refuses_existing_output_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_path = root / "manifest.json"
            payload_path = root / "payload.json"
            output = root / "existing"
            output.mkdir()
            marker = output / "keep.txt"
            marker.write_text("keep", encoding="utf-8")
            manifest_path.write_text(json.dumps(example_manifest()), encoding="utf-8")
            payload_path.write_text(json.dumps(filled_payload()), encoding="utf-8")
            with self.assertRaises(FileExistsError):
                generator.generate(manifest_path, payload_path, output)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_generator_rejects_unsupported_template_version_before_creating_output(self):
        manifest = example_manifest()
        manifest["template_versions"]["analytical_report"] = "unknown/9.9"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_path = root / "manifest.json"
            payload_path = root / "payload.json"
            output = root / "not-created"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            payload_path.write_text(json.dumps(filled_payload()), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported analytical_report template version"):
                generator.generate(manifest_path, payload_path, output)
            self.assertFalse(output.exists())

    def test_generator_rejects_unresolved_or_reordered_template_placeholders(self):
        manifest = example_manifest()
        payload = filled_payload()
        payload["documents"]["ZHAKIN_TEAM_CONCLUSION"]["values"][8]["placeholder"] = "[wrong]"
        with self.assertRaisesRegex(ValueError, "placeholder sequence mismatch"):
            generator.render_html(manifest, payload, "ZHAKIN_TEAM_CONCLUSION")


if __name__ == "__main__":
    unittest.main(verbosity=2)
