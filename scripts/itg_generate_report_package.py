#!/usr/bin/env python3
"""Generate two separate ITG PDF draft artifacts from one frozen package manifest.

Generation is not approval or issue. The command never overwrites an existing
output directory and preserves the source manifest and payload unchanged.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = ROOT / "docs/international-trading-group/templates"
SCHEMA_PATH = ROOT / "docs/international-trading-group/schemas/report-package-manifest.schema.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from itg_validate_report_package import validate_manifest  # noqa: E402

SUPPORTED_TEMPLATE_VERSIONS = {
    "analytical_report": "itg-analytical-report-template/1.0",
    "written_conclusion": "itg-written-conclusion-template/1.0",
}
TEMPLATES = {
    "ANALYTICAL_REPORT": {
        "file": TEMPLATE_ROOT / "itg-analytical-report-template.html",
        "version_key": "analytical_report",
        "filename": "analytical-report.pdf",
    },
    "ZHAKIN_TEAM_CONCLUSION": {
        "file": TEMPLATE_ROOT / "itg-written-conclusion-template.html",
        "version_key": "written_conclusion",
        "filename": "zhakin-team-conclusion.pdf",
    },
}
PLACEHOLDER_RE = re.compile(r"\[[^\[\]]+\]")
SHA_RE = re.compile(r"^sha256:[0-9a-fA-F]{64}$")


def canonical_json_bytes(value: dict[str, Any]) -> bytes:
    """Canonical JSON serialization v1: UTF-8, sorted keys, compact separators."""
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def sha256_prefixed(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def placeholder_tokens(template_path: Path) -> list[str]:
    return PLACEHOLDER_RE.findall(template_path.read_text(encoding="utf-8"))


def scaffold_payload(path: Path) -> None:
    """Write an ordered, template-version-bound content-entry scaffold."""
    documents: dict[str, Any] = {}
    for artifact_type, spec in TEMPLATES.items():
        tokens = placeholder_tokens(spec["file"])
        auto_indices = (
            {0, 1, 2, 3, 4, 5, 6, 7, 12, len(tokens) - 2, len(tokens) - 1}
            if artifact_type == "ANALYTICAL_REPORT"
            else set(range(8))
        )
        documents[artifact_type] = {
            "template_file": spec["file"].name,
            "template_version_key": spec["version_key"],
            "values": [
                {
                    "placeholder": token,
                    "value": None if index in auto_indices else "NOT PROVIDED",
                }
                for index, token in enumerate(tokens)
            ],
        }
    payload = {
        "payload_schema": "ITG-REPORT-CONTENT/1.0",
        "documents": documents,
        "instructions": (
            "Fill every non-null value with approved, non-sensitive text. "
            "Null entries are manifest-derived metadata and are filled by the generator. "
            "Use explicit labels such as NOT PROVIDED / NOT CHECKED for missing information. "
            "Values are plain text; HTML is escaped."
        ),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def _manifest_metadata(manifest: dict[str, Any], artifact_type: str) -> dict[int, str]:
    artifact = next(a for a in manifest["artifacts"] if a["artifact_type"] == artifact_type)
    deal = manifest["deal_binding"]
    evidence = manifest["evidence_binding"]
    package = f'{manifest["package_id"]} / r{manifest["package_revision"]}'
    deal_version = f'{deal["deal_id"]} / v{deal["deal_version_no"]}'
    snapshot_hash = deal["snapshot_hash"]
    evidence_hash = evidence["evidence_set_hash"]
    created_date = datetime.fromisoformat(
        manifest["created_at"].replace("Z", "+00:00")
    ).strftime("%d.%m.%Y")
    if artifact_type == "ANALYTICAL_REPORT":
        return {
            0: artifact["artifact_id"],
            1: package,
            2: snapshot_hash,
            3: evidence_hash,
            4: deal_version,
            5: created_date,
            6: datetime.fromisoformat(
                manifest["evidence_binding"]["evidence_cutoff_at"].replace("Z", "+00:00")
            ).strftime("%d.%m.%Y"),
            7: manifest["package_status"],
            12: manifest["standard_version"],
            -2: artifact["artifact_id"],
            -1: "r" + str(manifest["package_revision"]),
        }
    return {
        0: artifact["artifact_id"],
        1: deal_version,
        2: package,
        3: evidence["evidence_cutoff_at"],
        4: snapshot_hash,
        5: evidence_hash,
        6: manifest["standard_version"],
        7: manifest["template_versions"]["written_conclusion"],
    }


def render_html(
    manifest: dict[str, Any], payload: dict[str, Any], artifact_type: str
) -> str:
    spec = TEMPLATES[artifact_type]
    document = payload.get("documents", {}).get(artifact_type)
    if not isinstance(document, dict):
        raise ValueError(f"payload.documents.{artifact_type} is required")
    if document.get("template_file") != spec["file"].name:
        raise ValueError(f"{artifact_type}: template_file does not match the pinned template")
    if document.get("template_version_key") != spec["version_key"]:
        raise ValueError(f"{artifact_type}: template_version_key mismatch")

    tokens = placeholder_tokens(spec["file"])
    entries = document.get("values")
    if not isinstance(entries, list) or len(entries) != len(tokens):
        raise ValueError(
            f"{artifact_type}: values must contain exactly {len(tokens)} ordered entries"
        )
    values: list[str | None] = []
    for index, (token, entry) in enumerate(zip(tokens, entries)):
        if not isinstance(entry, dict) or entry.get("placeholder") != token:
            raise ValueError(
                f"{artifact_type}: placeholder sequence mismatch at index {index}; "
                "regenerate scaffold for this exact template version"
            )
        value = entry.get("value")
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(
                f"{artifact_type}: value at index {index} must be non-empty text or null"
            )
        values.append(value)

    metadata = _manifest_metadata(manifest, artifact_type)
    for index, value in metadata.items():
        # Metadata bindings are always taken from the manifest, never user payload.
        values[index] = value

    unresolved = [
        f"{index}:{token}" for index, (token, value) in enumerate(zip(tokens, values))
        if value is None
    ]
    if unresolved:
        raise ValueError(
            f"{artifact_type}: unresolved placeholders at " + ", ".join(unresolved)
        )

    source = spec["file"].read_text(encoding="utf-8")
    iterator = iter(values)
    rendered = PLACEHOLDER_RE.sub(
        lambda _match: html.escape(next(iterator) or "", quote=False), source
    )
    return rendered


def verify_pdf(path: Path, required_text: list[str]) -> int:
    reader = PdfReader(str(path), strict=True)
    if not reader.pages:
        raise ValueError(f"{path.name}: PDF has no pages")
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    if len(extracted.strip()) < 100:
        raise ValueError(f"{path.name}: extracted PDF text is unexpectedly short")
    for value in required_text:
        if value not in extracted:
            raise ValueError(f"{path.name}: required binding not found in PDF text: {value}")
    for page_number, page in enumerate(reader.pages, start=1):
        box = page.mediabox
        width, height = float(box.width), float(box.height)
        # A4 in PDF points is 595.276 x 841.890; allow 2pt renderer tolerance.
        if abs(width - 595.276) > 2 or abs(height - 841.890) > 2:
            raise ValueError(
                f"{path.name}: page {page_number} is not A4 "
                f"({width:.2f} x {height:.2f} pt)"
            )
    return len(reader.pages)


def generate(manifest_path: Path, payload_path: Path, output_dir: Path) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    payload = load_json(payload_path)
    schema = load_json(SCHEMA_PATH)
    errors = validate_manifest(manifest, schema)
    for key, supported_version in SUPPORTED_TEMPLATE_VERSIONS.items():
        if manifest.get("template_versions", {}).get(key) != supported_version:
            errors.append(
                f"unsupported {key} template version; generator supports {supported_version}"
            )
    if errors:
        raise ValueError("manifest validation failed:\n- " + "\n- ".join(errors))
    if manifest["package_status"] not in ("DRAFT", "READY_FOR_REVIEW"):
        raise ValueError(
            "generation is limited to DRAFT or READY_FOR_REVIEW packages; "
            "approval/issue is a separate controlled operation"
        )
    if payload.get("payload_schema") != "ITG-REPORT-CONTENT/1.0":
        raise ValueError("unsupported payload_schema")
    if output_dir.exists() or output_dir.is_symlink():
        raise FileExistsError(f"refusing to overwrite existing output path: {output_dir}")
    if not output_dir.parent.exists():
        raise FileNotFoundError(f"output parent directory does not exist: {output_dir.parent}")

    output_dir.mkdir(mode=0o700)
    output_manifest = copy.deepcopy(manifest)
    pages: dict[str, int] = {}
    cutoff_datetime = datetime.fromisoformat(
        manifest["evidence_binding"]["evidence_cutoff_at"].replace("Z", "+00:00")
    )
    required_binding_text = [
        manifest["package_id"],
        manifest["deal_binding"]["deal_id"],
    ]
    try:
        for artifact_type, spec in TEMPLATES.items():
            artifact = next(
                a for a in output_manifest["artifacts"]
                if a["artifact_type"] == artifact_type
            )
            if artifact["template_version"] != manifest["template_versions"][spec["version_key"]]:
                raise ValueError(f"{artifact_type}: manifest template binding mismatch")
            html_source = render_html(manifest, payload, artifact_type)
            pdf_path = output_dir / spec["filename"]
            HTML(string=html_source, base_url=str(spec["file"].parent)).write_pdf(
                target=str(pdf_path), presentational_hints=True
            )
            document_bindings = list(required_binding_text)
            if artifact_type == "ANALYTICAL_REPORT":
                document_bindings.append(cutoff_datetime.strftime("%d.%m.%Y"))
            else:
                document_bindings.append(manifest["evidence_binding"]["evidence_cutoff_at"])
            page_count = verify_pdf(pdf_path, document_bindings)
            pages[artifact_type] = page_count
            artifact["content_hash"] = sha256_prefixed(pdf_path.read_bytes())
            artifact["storage_ref"] = spec["filename"]

        hashes = [a["content_hash"] for a in output_manifest["artifacts"]]
        if len(set(hashes)) != 2:
            raise ValueError("two generated artifacts unexpectedly have identical content hashes")

        # manifest_hash covers the final manifest with its own hash field omitted.
        output_manifest.pop("manifest_hash", None)
        output_manifest["manifest_hash"] = sha256_prefixed(canonical_json_bytes(output_manifest))
        final_errors = validate_manifest(output_manifest, schema)
        if final_errors:
            raise ValueError("generated manifest validation failed:\n- " + "\n- ".join(final_errors))

        manifest_output = output_dir / "package-manifest.json"
        with manifest_output.open("x", encoding="utf-8") as stream:
            json.dump(output_manifest, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")

        summary = {
            "package_id": manifest["package_id"],
            "package_revision": manifest["package_revision"],
            "deal_id": manifest["deal_binding"]["deal_id"],
            "deal_version_id": manifest["deal_binding"]["deal_version_id"],
            "evidence_cutoff_at": manifest["evidence_binding"]["evidence_cutoff_at"],
            "artifacts": [
                {
                    "artifact_type": a["artifact_type"],
                    "file": a["storage_ref"],
                    "sha256": a["content_hash"],
                    "pages": pages[a["artifact_type"]],
                }
                for a in output_manifest["artifacts"]
            ],
            "manifest_hash": output_manifest["manifest_hash"],
            "package_status": manifest["package_status"],
            "release_issued": False,
            "note": "Generated draft PDFs only. Human render/security review and formal approval remain outstanding.",
        }
        with (output_dir / "generation-summary.json").open("x", encoding="utf-8") as stream:
            json.dump(summary, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        return summary
    except Exception:
        # Never leave a partially generated package looking complete.
        for child in output_dir.iterdir():
            if child.is_file() and not child.is_symlink():
                child.unlink()
        output_dir.rmdir()
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate two separate A4 ITG draft PDFs from one validated manifest."
    )
    parser.add_argument("--manifest", type=Path, help="Source report-package manifest JSON")
    parser.add_argument("--payload", type=Path, help="Ordered report content payload JSON")
    parser.add_argument("--output-dir", type=Path, help="New, non-existing output directory")
    parser.add_argument(
        "--scaffold", type=Path,
        help="Write a template-version-specific content payload scaffold and exit",
    )
    args = parser.parse_args(argv)
    try:
        if args.scaffold:
            scaffold_payload(args.scaffold)
            print(f"SCAFFOLD_CREATED: {args.scaffold}")
            return 0
        if not args.manifest or not args.payload or not args.output_dir:
            parser.error("--manifest, --payload and --output-dir are required unless --scaffold is used")
        summary = generate(args.manifest, args.payload, args.output_dir)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, StopIteration) as exc:
        print(f"GENERATION_BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
