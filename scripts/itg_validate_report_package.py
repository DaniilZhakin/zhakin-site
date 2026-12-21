#!/usr/bin/env python3
"""Fail-closed validation for ITG's two-artifact report package manifest.

This tool validates a package contract only. It does not render PDFs, issue
reports, approve transactions, access evidence storage, or change package state.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "docs/international-trading-group/schemas/report-package-manifest.schema.json"
QA_FIELDS = (
    "structural",
    "traceability",
    "cross_document_consistency",
    "render_review",
    "security_review",
    "human_review",
)
EXPECTED_ARTIFACTS = {
    "ANALYTICAL_REPORT": "analytical_report",
    "ZHAKIN_TEAM_CONCLUSION": "written_conclusion",
}
HASH_RE = re.compile(r"^sha256:[a-fA-F0-9]{64}$")


def _parse_datetime(value: str, field: str) -> tuple[datetime | None, str | None]:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None, f"{field} must be an ISO-8601 timestamp"
    if parsed.tzinfo is None:
        return None, f"{field} must include a timezone"
    return parsed, None


def validate_manifest(
    manifest: dict[str, Any],
    schema: dict[str, Any],
    *,
    require_final_ready: bool = False,
) -> list[str]:
    """Return all schema and cross-field errors; never mutate the input."""
    errors: list[str] = []
    validator = Draft202012Validator(
        schema, format_checker=Draft202012Validator.FORMAT_CHECKER
    )
    for error in validator.iter_errors(manifest):
        location = ".".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"{location}: {error.message}")

    if not isinstance(manifest, dict):
        return errors or ["manifest must be a JSON object"]

    artifacts = manifest.get("artifacts")
    template_versions = manifest.get("template_versions")
    if isinstance(artifacts, list) and isinstance(template_versions, dict):
        artifact_ids = [
            item.get("artifact_id")
            for item in artifacts
            if isinstance(item, dict) and isinstance(item.get("artifact_id"), str)
        ]
        if len(artifact_ids) != len(set(artifact_ids)):
            errors.append("artifacts: artifact_id values must be unique")

        observed_types = [
            item.get("artifact_type")
            for item in artifacts
            if isinstance(item, dict) and isinstance(item.get("artifact_type"), str)
        ]
        if len(observed_types) == 2 and set(observed_types) != set(EXPECTED_ARTIFACTS):
            errors.append(
                "artifacts: package must contain exactly one analytical report "
                "and one separate ZHAKIN TEAM conclusion"
            )

        for item in artifacts:
            if not isinstance(item, dict):
                continue
            artifact_type = item.get("artifact_type")
            version_key = (
                EXPECTED_ARTIFACTS.get(artifact_type)
                if isinstance(artifact_type, str)
                else None
            )
            if version_key:
                expected = template_versions.get(version_key)
                if expected is not None and item.get("template_version") != expected:
                    errors.append(
                        f"artifacts[{item.get('artifact_id', '?')}]: template_version "
                        f"does not match template_versions.{version_key}"
                    )
            storage_ref = item.get("storage_ref")
            if isinstance(storage_ref, str):
                normalized = storage_ref.replace("\\", "/")
                parts = normalized.split("/")
                if ".." in parts:
                    errors.append(
                        f"artifacts[{item.get('artifact_id', '?')}]: "
                        "storage_ref must not contain path traversal"
                    )
                if normalized.startswith(("/", "~")) or re.match(r"^[A-Za-z]:/", normalized):
                    errors.append(
                        f"artifacts[{item.get('artifact_id', '?')}]: "
                        "storage_ref must be an opaque storage reference, not a local path"
                    )
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://[^/]*@", normalized):
                    errors.append(
                        f"artifacts[{item.get('artifact_id', '?')}]: "
                        "storage_ref must not embed credentials"
                    )

    evidence = manifest.get("evidence_binding")
    if isinstance(evidence, dict):
        refs = evidence.get("evidence_refs")
        if isinstance(refs, list):
            keys = [
                (item.get("evidence_id"), item.get("evidence_version"))
                for item in refs
                if isinstance(item, dict)
                and isinstance(item.get("evidence_id"), str)
                and isinstance(item.get("evidence_version"), int)
                and not isinstance(item.get("evidence_version"), bool)
            ]
            if len(keys) != len(set(keys)):
                errors.append(
                    "evidence_binding.evidence_refs: evidence_id/version pairs must be unique"
                )

        created_at = manifest.get("created_at")
        cutoff_at = evidence.get("evidence_cutoff_at")
        if isinstance(created_at, str) and isinstance(cutoff_at, str):
            created, created_error = _parse_datetime(created_at, "created_at")
            cutoff, cutoff_error = _parse_datetime(cutoff_at, "evidence_cutoff_at")
            if created_error:
                errors.append(created_error)
            if cutoff_error:
                errors.append(cutoff_error)
            if created and cutoff and cutoff > created:
                errors.append(
                    "evidence_binding.evidence_cutoff_at must not be later than created_at"
                )

    qa = manifest.get("qa")
    if isinstance(qa, dict):
        missing = [field for field in QA_FIELDS if field not in qa]
        if missing:
            errors.append("qa: missing required checks: " + ", ".join(missing))
        if manifest.get("package_status") == "FINAL" or require_final_ready:
            failed = [field for field in QA_FIELDS if qa.get(field) != "PASS"]
            if failed:
                errors.append(
                    "release blocked: all QA checks must be PASS; not passed: "
                    + ", ".join(failed)
                )

    if require_final_ready and manifest.get("package_status") != "APPROVED_FOR_ISSUE":
        errors.append(
            "release blocked: package_status must be APPROVED_FOR_ISSUE; "
            "this validator never issues or approves a package"
        )

    manifest_hash = manifest.get("manifest_hash")
    if isinstance(manifest_hash, str) and not HASH_RE.fullmatch(manifest_hash):
        errors.append("manifest_hash must be a sha256 digest with 64 hexadecimal characters")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate an ITG report-package manifest; does not generate or issue PDFs."
    )
    parser.add_argument("manifest", type=Path, help="Path to a JSON package manifest")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument(
        "--require-final-ready",
        action="store_true",
        help="Require APPROVED_FOR_ISSUE and PASS on every mandatory QA check",
    )
    args = parser.parse_args(argv)

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"INPUT_ERROR: {exc}", file=sys.stderr)
        return 2

    errors = validate_manifest(
        manifest, schema, require_final_ready=args.require_final_ready
    )
    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1

    print("VALIDATION_SUCCESS")
    print("Scope: manifest contract only; no PDF rendering, approval or issue performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
