#!/usr/bin/env python3
"""Read-only coordinator for ZHAKIN site automation workflows."""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

API = "https://api.github.com"
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "DaniilZhakin/zhakin-site")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
REPORT_DIR = Path("command-ai-report")
EXPECTED = {
    "autonomous-site-audit.yml": "Production site audit",
    "seo-monitoring.yml": "SEO monitoring",
    "seo-recovery-orchestrator.yml": "SEO recovery orchestration",
    "seo-robots-audit.yml": "Robots and crawl audit",
    "seo-trend-intelligence.yml": "SEO trend intelligence",
    "analytical-monitoring-refresh.yml": "Analytical monitoring refresh",
    "digital-profile-integrity.yml": "Digital profile integrity",
    "institutional-registry-integrity.yml": "Institutional registry integrity",
    "project-registry-integrity.yml": "Project registry integrity",
    "publication-integrity.yml": "Publication integrity",
    "zhak-knowledge-integrity.yml": "Knowledge integrity",
}
STALE_AFTER = timedelta(hours=36)
EVENT_DRIVEN = {
    "digital-profile-integrity.yml",
    "institutional-registry-integrity.yml",
    "project-registry-integrity.yml",
    "publication-integrity.yml",
    "zhak-knowledge-integrity.yml",
}


def api_get(path: str) -> dict:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(f"{API}{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def assess_workflow(filename: str, workflow: dict | None, latest_run: dict | None, now: datetime, cadence_hours: int | None = 36) -> dict:
    if workflow is None:
        return {"file": filename, "status": "MISSING", "severity": "critical", "detail": "Workflow file not found in GitHub Actions inventory."}
    if workflow.get("state") != "active":
        return {"file": filename, "id": workflow.get("id"), "status": "DISABLED", "severity": "critical", "detail": f"Workflow state: {workflow.get('state')}."}
    if latest_run is None:
        state = "NOT_YET_TRIGGERED" if cadence_hours is None else "NO_RUN"
        detail = "Event-driven validator has no recorded trigger yet." if cadence_hours is None else "No workflow run is recorded yet."
        return {"file": filename, "id": workflow.get("id"), "status": state, "severity": "warning", "detail": detail}
    status = latest_run.get("status", "unknown")
    conclusion = latest_run.get("conclusion")
    updated = latest_run.get("updated_at")
    age = None
    if updated:
        age = now - datetime.fromisoformat(updated.replace("Z", "+00:00"))
    if status != "completed":
        return {"file": filename, "id": workflow.get("id"), "status": "RUNNING", "severity": "warning", "detail": f"Latest run is {status}.", "run_url": latest_run.get("html_url")}
    if conclusion not in ("success", "neutral", "skipped"):
        return {"file": filename, "id": workflow.get("id"), "status": "FAILED", "severity": "critical", "detail": f"Latest run conclusion: {conclusion}.", "run_url": latest_run.get("html_url")}
    if cadence_hours is None:
        return {"file": filename, "id": workflow.get("id"), "status": "HEALTHY", "severity": "ok", "detail": f"Latest event-triggered validation: {conclusion}; no recurring schedule is configured.", "run_url": latest_run.get("html_url")}
    if age is not None and age > timedelta(hours=cadence_hours):
        return {"file": filename, "id": workflow.get("id"), "status": "STALE", "severity": "warning", "detail": f"Last run is older than {cadence_hours} hours.", "run_url": latest_run.get("html_url")}
    return {"file": filename, "id": workflow.get("id"), "status": "HEALTHY", "severity": "ok", "detail": f"Latest run: {conclusion}.", "run_url": latest_run.get("html_url")}


def build_report(now: datetime, workflows: list[dict], latest_runs: dict[str, dict | None]) -> dict:
    by_path = {item.get("path", "").rsplit("/", 1)[-1]: item for item in workflows}
    results = []
    for filename, label in EXPECTED.items():
        cadence = None if filename in EVENT_DRIVEN else 36
        item = assess_workflow(filename, by_path.get(filename), latest_runs.get(filename), now, cadence_hours=cadence)
        item["name"] = label
        results.append(item)
    return {
        "generated_at": now.isoformat(),
        "repository": REPOSITORY,
        "mode": "read-only",
        "summary": {
            "total": len(results),
            "healthy": sum(x["severity"] == "ok" for x in results),
            "warnings": sum(x["severity"] == "warning" for x in results),
            "critical": sum(x["severity"] == "critical" for x in results),
        },
        "robots": results,
    }


def render_markdown(report: dict) -> str:
    s = report["summary"]
    lines = ["# ZHAKIN COMMAND AI — automation status", "", f"- Generated: {report['generated_at']}", f"- Repository: {report['repository']}", "- Mode: read-only", "", f"**Healthy:** {s['healthy']} · **Warnings:** {s['warnings']} · **Critical:** {s['critical']}", "", "| Robot | State | Detail |", "|---|---|---|"]
    for item in report["robots"]:
        lines.append(f"| {item['name']} ({item['file']}) | {item['status']} | {item['detail']} |")
    lines += ["", "The coordinator observes workflow configuration and latest run metadata only. It does not dispatch, modify, merge, or deploy workflows.", ""]
    return "\n".join(lines)


def main() -> int:
    if not TOKEN:
        print("GH_TOKEN or GITHUB_TOKEN is required for the read-only Actions API audit.", file=sys.stderr)
        return 2
    try:
        inventory = api_get(f"/repos/{REPOSITORY}/actions/workflows?per_page=100").get("workflows", [])
        by_path = {item.get("path", "").rsplit("/", 1)[-1]: item for item in inventory}
        latest = {}
        for filename in EXPECTED:
            workflow = by_path.get(filename)
            if not workflow:
                latest[filename] = None
                continue
            runs = api_get(f"/repos/{REPOSITORY}/actions/workflows/{workflow['id']}/runs?per_page=1").get("workflow_runs", [])
            latest[filename] = runs[0] if runs else None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, KeyError) as exc:
        print(f"GitHub Actions API audit failed: {exc}", file=sys.stderr)
        return 2
    report = build_report(datetime.now(timezone.utc), inventory, latest)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "latest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (REPORT_DIR / "LATEST.md").write_text(render_markdown(report), encoding="utf-8")
    print(render_markdown(report))
    return 1 if report["summary"]["critical"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
