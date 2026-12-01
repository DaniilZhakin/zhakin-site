#!/usr/bin/env python3
"""Guardrails for workflows that publish generated repository data."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
WRITERS = (
    ".github/workflows/seo-trend-intelligence.yml",
    ".github/workflows/seo-incident-intelligence.yml",
    ".github/workflows/seo-recovery-intelligence.yml",
    ".github/workflows/seo-recovery-orchestrator.yml",
    ".github/workflows/seo-recovery-verification.yml",
    ".github/workflows/analytical-monitoring-refresh.yml",
    ".github/workflows/publication-context.yml",
    ".github/workflows/seo-anomaly-intelligence.yml",
)
errors = []

for relative in WRITERS:
    path = ROOT / relative
    if not path.is_file():
        errors.append(f"missing writer workflow: {relative}")
        continue
    content = path.read_text(encoding="utf-8")
    if "bash scripts/ci/safe-push.sh" not in content:
        errors.append(f"{relative}: missing shared safe-push invocation")
    if re.search(r"(?m)^\s*git\s+push(?:\s|$)", content):
        errors.append(f"{relative}: direct git push is forbidden")

orchestrator = (ROOT / WRITERS[3]).read_text(encoding="utf-8")
if "bash scripts/ci/safe-push.sh main" not in orchestrator:
    errors.append("SEO Recovery Orchestrator must retain its explicit main target")

helper_path = ROOT / "scripts/ci/safe-push.sh"
if not helper_path.is_file():
    errors.append("missing scripts/ci/safe-push.sh")
else:
    helper = helper_path.read_text(encoding="utf-8")
    for required in ("git fetch", "git rebase", "git push origin", "for attempt in 1 2 3 4"):
        if required not in helper:
            errors.append(f"safe-push helper missing required operation: {required}")
    if re.search(r"(?i)(--force(?:-with-lease)?|\s-f\s)", helper):
        errors.append("safe-push helper must never force-push")

if errors:
    print("\n".join(f"FAIL: {error}" for error in errors))
    sys.exit(1)

print(f"PASS: {len(WRITERS)} writer workflows use the shared non-force safe-push helper.")
