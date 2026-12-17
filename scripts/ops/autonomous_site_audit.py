#!/usr/bin/env python3
"""Read-only production audit robot for Жакин.рф.

Fetches public pages, evaluates basic availability/SEO/performance signals,
and writes machine-readable and human-readable reports. It never mutates the
website, repository, DNS, credentials, or production configuration.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

SITE = os.environ.get("SITE_URL", "https://xn--80alhhq.xn--p1ai").rstrip("/")
TIMEOUT_SECONDS = 15
MAX_WORKERS = 4
SLOW_WARNING_MS = 1800
# Structured data is a route-level recommendation, not a universal indexability
# requirement. Keep this allowlist narrow and review it when page purposes change.
JSON_LD_RECOMMENDED_PATHS = {
    "/centers",
    "/centers/analytical/monitoring.html",
    "/centers/asset-valuation",
}
USER_AGENT = "ZHAKIN-Site-Audit-Robot/1.0 (+https://xn--80alhhq.xn--p1ai)"


class SignalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.canonical: str | None = None
        self.json_ld = False
        self.noindex = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag.lower() == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical = values.get("href", "")
        if tag.lower() == "script" and "ld+json" in values.get("type", "").lower():
            self.json_ld = True
        if tag.lower() == "meta" and values.get("name", "").lower() == "robots":
            self.noindex = "noindex" in values.get("content", "").lower()


def fetch(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(2_000_001)
            elapsed = round((time.monotonic() - started) * 1000)
            return {
                "url": url,
                "status_code": response.status,
                "headers": dict(response.headers.items()),
                "body": body[:2_000_000].decode("utf-8", errors="replace"),
                "response_time_ms": elapsed,
                "error": None,
            }
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "url": url,
            "status_code": None,
            "headers": {},
            "body": "",
            "response_time_ms": round((time.monotonic() - started) * 1000),
            "error": str(exc)[:500],
        }


def normalized_url(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    path = parsed.path or "/"
    if path != "/":
        path = path.rstrip("/")
    return urllib.parse.urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), path, "", ""))


def check_robots() -> dict:
    result = fetch(SITE + "/robots.txt")
    body = result["body"]
    ok = result["status_code"] == 200 and "User-agent: *" in body and "Allow: /" in body and (SITE + "/sitemap.xml") in body
    return {
        "name": "robots.txt",
        "status": "ok" if ok else "failed",
        "url": result["url"],
        "response_time_ms": result["response_time_ms"],
        "detail": "Crawl policy and sitemap declaration detected." if ok else (result["error"] or "robots policy or sitemap declaration missing."),
    }


def check_sitemap() -> tuple[dict, list[str]]:
    result = fetch(SITE + "/sitemap.xml")
    urls: list[str] = []
    error = result["error"]
    try:
        root = ET.fromstring(result["body"])
        urls = [node.text.strip() for node in root.iter() if node.tag.endswith("loc") and node.text]
    except ET.ParseError as exc:
        error = str(exc)
    parsed_site = urllib.parse.urlsplit(SITE)
    unique = len(urls) == len(set(urls))
    same_host = all(urllib.parse.urlsplit(url).netloc == parsed_site.netloc for url in urls)
    ok = result["status_code"] == 200 and bool(urls) and unique and same_host and not error
    return ({
        "name": "sitemap.xml",
        "status": "ok" if ok else "failed",
        "url": result["url"],
        "response_time_ms": result["response_time_ms"],
        "detail": f"{len(urls)} URLs; unique={unique}; same_host={same_host}." if ok else (error or f"Sitemap validation failed: {len(urls)} URLs, unique={unique}, same_host={same_host}."),
    }, urls)


def json_ld_is_recommended(url: str) -> bool:
    """Return whether JSON-LD is recommended for this route's current purpose."""
    path = urllib.parse.urlsplit(url).path or "/"
    if path != "/":
        path = path.rstrip("/")
    return path in JSON_LD_RECOMMENDED_PATHS


def check_page(url: str) -> dict:
    result = fetch(url)
    issues: list[str] = []
    status_code = result["status_code"]
    if status_code != 200:
        issues.append(result["error"] or f"HTTP {status_code}")
        return {
            "name": "page",
            "status": "failed",
            "url": url,
            "response_time_ms": result["response_time_ms"],
            "detail": "; ".join(issues),
        }

    parser = SignalParser()
    try:
        parser.feed(result["body"])
    except Exception as exc:  # malformed HTML must not abort the entire audit
        issues.append(f"HTML parsing: {str(exc)[:120]}")

    if not parser.canonical or normalized_url(urllib.parse.urljoin(url, parser.canonical)) != normalized_url(url):
        issues.append("canonical missing or mismatched")
    if parser.noindex or "noindex" in result["headers"].get("X-Robots-Tag", "").lower():
        issues.append("noindex directive present")
    if not parser.json_ld and json_ld_is_recommended(url):
        issues.append("JSON-LD missing (recommended for this route)")
    if result["response_time_ms"] >= SLOW_WARNING_MS:
        issues.append(f"slow response: {result['response_time_ms']} ms")

    severe = any(item.startswith("noindex") for item in issues)
    status = "failed" if severe else ("warning" if issues else "ok")
    return {
        "name": "page",
        "status": status,
        "url": url,
        "response_time_ms": result["response_time_ms"],
        "detail": "; ".join(issues) if issues else "HTTP 200; canonical and indexability signals present.",
    }


def run_audit() -> dict:
    generated_at = datetime.now(timezone.utc).isoformat()
    checks = [check_robots()]
    sitemap_check, urls = check_sitemap()
    checks.append(sitemap_check)

    if not urls:
        urls = [SITE + "/", SITE + "/about.html", SITE + "/projects.html", SITE + "/publications.html"]
        checks.append({
            "name": "sitemap fallback",
            "status": "warning",
            "detail": "Sitemap unavailable; a small core-page sample is used.",
        })

    page_urls = [url for url in urls if urllib.parse.urlsplit(url).path.lower().endswith((".html", "/"))]
    page_urls = list(dict.fromkeys(page_urls))[:100]
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        checks.extend(pool.map(check_page, page_urls))

    counts = {status: sum(1 for item in checks if item["status"] == status) for status in ("ok", "warning", "failed")}
    response_times = [item["response_time_ms"] for item in checks if "response_time_ms" in item]
    return {
        "schema_version": "1.0",
        "generated_at": generated_at,
        "site": SITE,
        "operating_mode": "read_only_audit",
        "production_mutations": False,
        "pages_checked": len(page_urls),
        "summary": counts,
        "response_time_ms": {
            "average": round(sum(response_times) / len(response_times), 1) if response_times else None,
            "maximum": max(response_times) if response_times else None,
        },
        "checks": checks,
    }


def write_reports(report: dict) -> None:
    output = Path("autonomous-audit-report")
    output.mkdir(parents=True, exist_ok=True)
    (output / "latest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Жакин.рф — Autonomous Site Audit",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Site: {report['site']}",
        f"- Mode: read-only; production mutations disabled",
        f"- Pages checked: {report['pages_checked']}",
        f"- Results: OK={report['summary']['ok']}, WARNING={report['summary']['warning']}, FAILED={report['summary']['failed']}",
        f"- Response time: average={report['response_time_ms']['average']} ms; maximum={report['response_time_ms']['maximum']} ms",
        "",
        "| Check | Status | Response | Detail |",
        "|---|---|---:|---|",
    ]
    for item in report["checks"]:
        detail = item.get("detail", "").replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {item['name']} — {item.get('url', '')} | {item['status'].upper()} | {item.get('response_time_ms', '—')} ms | {detail} |")
    (output / "LATEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    report = run_audit()
    write_reports(report)
    print(json.dumps(report["summary"], ensure_ascii=False))
    return 1 if report["summary"]["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
