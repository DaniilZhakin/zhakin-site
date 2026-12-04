#!/usr/bin/env python3
"""Validate the publication graph, analytical directions, filtered navigation, context links, sitemap and SEO metadata."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "publications.html"
DIRECTIONS = ROOT / "publications" / "directions.html"
JS = ROOT / "assets/js/publications.js"
SITEMAP = ROOT / "sitemap.xml"
PUB_DIR = ROOT / "publications"

errors = []

index_text = INDEX.read_text(encoding="utf-8")
directions_text = DIRECTIONS.read_text(encoding="utf-8")
js_text = JS.read_text(encoding="utf-8")
sitemap_text = SITEMAP.read_text(encoding="utf-8")

index_paths = sorted(set(re.findall(r'href=["\'](/publications/[^"\'#?]+\.html)', index_text)))
classified = dict(re.findall(r'["\'](/publications/[^"\']+\.html)["\']\s*:\s*["\']([a-z]+)["\']', js_text))

direction_groups = {
    "finance": {
        "label": "Финансы и инвестиции",
        "paths": {
            "/publications/money-financial-system.html",
            "/publications/digital-ruble.html",
            "/publications/ai-financial-system.html",
            "/publications/price-discovery.html",
            "/publications/money-capital-friction.html",
            "/publications/expensive-money.html",
            "/publications/ai-markets-valuation.html",
        },
    },
    "ai": {
        "label": "AI и государство",
        "paths": {
            "/publications/ai-parliament.html",
            "/publications/ai-infrastructure.html",
            "/publications/ai-decision-responsibility.html",
            "/publications/ai-cost-economics.html",
            "/publications/ai-infrastructure-economy.html",
            "/publications/human-value-ai.html",
            "/publications/robotics-economics.html",
        },
    },
    "law": {
        "label": "Право и институты",
        "paths": {
            "/publications/understanding-state-and-law.html",
            "/publications/legal-architecture.html",
            "/publications/machiavelli-centers-of-influence.html",
            "/publications/machiavelli-truth-and-governance.html",
            "/publications/machiavelli-to-hobbes-state-security.html",
        },
    },
    "infra": {
        "label": "Инфраструктура и экономика",
        "paths": {
            "/publications/food-infrastructure.html",
            "/publications/grain-global-market.html",
            "/publications/emergency-readiness.html",
            "/publications/platform-economy-infrastructure.html",
        },
    },
    "strategy": {
        "label": "Стратегическое развитие",
        "paths": {
            "/publications/economic-transition-1990s.html",
            "/publications/future-without-money.html",
            "/publications/intellectual-economy.html",
            "/publications/capital-requires-proof.html",
            "/publications/naruto-hidden-meanings.html",
            "/publications/personal-growth-hidden-meanings.html",
            "/publications/hidden-matrix.html",
            "/publications/system-workability.html",
            "/publications/economy-growth-living-standards.html",
            "/publications/future-office-operating-model.html",
            "/publications/virtue-fortuna-strategy.html",
            "/publications/management-modernization-technology-era.html",
        },
    },
    "geoeconomics": {
        "label": "Геоэкономика и международные процессы",
        "paths": {
            "/publications/sanctions-new-generation.html",
            "/publications/global-economy-after-sanctions.html",
            "/publications/global-economy-new-assets.html",
            "/publications/global-dependence-map.html",
            "/publications/digital-assets-settlement.html",
            "/publications/digital-sovereignty-satellite-networks.html",
            "/publications/global-trade-routes-finance.html",
        },
    },
}

expected_paths = set(index_paths)
expected_direction_paths = set().union(*(group["paths"] for group in direction_groups.values()))

if not index_paths:
    errors.append("publications.html: no publication links found")

if len(index_paths) != 42:
    errors.append(f"publication count: expected 42, found {len(index_paths)}")

missing_classification = [path for path in index_paths if path not in classified]
extra_classification = [path for path in classified if path not in index_paths]

if missing_classification:
    errors.append("missing classification: " + ", ".join(missing_classification))
if extra_classification:
    errors.append("classification points to non-index publication: " + ", ".join(extra_classification))

allowed_groups = set(direction_groups)
invalid_groups = sorted({group for group in classified.values() if group not in allowed_groups})
if invalid_groups:
    errors.append("invalid analytical groups: " + ", ".join(invalid_groups))

if expected_direction_paths != expected_paths:
    missing_direction = sorted(expected_paths - expected_direction_paths)
    extra_direction = sorted(expected_direction_paths - expected_paths)
    if missing_direction:
        errors.append("missing from analytical directions: " + ", ".join(missing_direction))
    if extra_direction:
        errors.append("analytical directions contain non-index publication: " + ", ".join(extra_direction))

for group_id, group in direction_groups.items():
    expected = group["paths"]
    actual = {path for path in expected_paths if classified.get(path) == group_id}
    if actual != expected:
        errors.append(
            f"direction mismatch [{group_id}]: expected {len(expected)}, classified {len(actual)}"
        )
    if group["label"] not in directions_text:
        errors.append(f"directions.html: missing direction label: {group['label']}")

# Validate that every direction-page publication link resolves to a real publication file.
# Exclude the directions page's own self-link from the publication graph.
direction_links = sorted(set(re.findall(r'href=["\'](/publications/(?!directions\.html(?:["\'#?]|$))[^"\'#?]+\.html)', directions_text)))
for path in direction_links:
    if not (ROOT / path.lstrip("/")).is_file():
        errors.append(f"directions.html: missing publication file: {path}")

if set(direction_links) != expected_direction_paths:
    missing_links = sorted(expected_direction_paths - set(direction_links))
    extra_links = sorted(set(direction_links) - expected_direction_paths)
    if missing_links:
        errors.append("directions.html missing links: " + ", ".join(missing_links))
    if extra_links:
        errors.append("directions.html extra links: " + ", ".join(extra_links))

# Validate one filtered publication-index entry point per analytical direction.
for group_id in direction_groups:
    expected_href = f'/publications.html?direction={group_id}'
    if expected_href not in directions_text:
        errors.append(f"directions.html: missing filtered entry point: {expected_href}")

if 'URLSearchParams(window.location.search)' not in js_text:
    errors.append("publications.js: filtered direction query handling missing")
if 'applyFilter(requestedDirection)' not in js_text:
    errors.append("publications.js: requested direction is not applied")
if 'button.setAttribute(\'aria-pressed\'' not in js_text:
    errors.append("publications.js: filter accessibility state handling missing")

if '<link rel="canonical"' not in directions_text:
    errors.append("directions.html: missing canonical")
if '"@type":"CollectionPage"' not in directions_text and '"@type": "CollectionPage"' not in directions_text:
    errors.append("directions.html: missing CollectionPage JSON-LD")

for path in index_paths:
    file_path = ROOT / path.lstrip("/")
    if not file_path.is_file():
        errors.append(f"missing publication file: {path}")
        continue
    text = file_path.read_text(encoding="utf-8")
    if '<link rel="canonical"' not in text:
        errors.append(f"missing canonical: {path}")
    if '"@type":"Article"' not in text and '"@type": "Article"' not in text:
        errors.append(f"missing Article JSON-LD: {path}")

    group_id = classified.get(path)
    if not group_id or group_id not in direction_groups:
        continue
    group = direction_groups[group_id]
    if '<div class="publication-context" data-publication-context="v1">' not in text:
        errors.append(f"publication context missing: {path}")
        continue

    if f'<div class="publication-context-direction">{group["label"]}</div>' not in text:
        errors.append(f"publication context direction mismatch: {path}")

    context_links_match = re.search(r'<div class="publication-context-links">(.*?)</div>', text, re.S)
    if not context_links_match:
        errors.append(f"publication context links missing: {path}")
        continue

    related_links = set(re.findall(r'href=["\'](/publications/[^"\'#?]+\.html)', context_links_match.group(1)))
    if len(related_links) > 4:
        errors.append(f"publication context has too many related links [{path}]: {len(related_links)}")
    wrong_group_related = sorted(related for related in related_links if classified.get(related) != group_id)
    if wrong_group_related:
        errors.append(f"publication context related links outside direction [{path}]: " + ", ".join(wrong_group_related))
    for related in related_links:
        if not (ROOT / related.lstrip("/")).is_file():
            errors.append(f"publication context link target missing: {path} -> {related}")

    if 'class="publication-context-map" href="/publications/directions.html"' not in text:
        errors.append(f"publication context map mismatch: {path}")
    if f'class="publication-context-index" href="/publications.html?direction={group_id}"' not in text:
        errors.append(f"publication context filtered entry mismatch: {path}")

# Validate sitemap XML and require every indexed publication to be discoverable.
try:
    sitemap_root = ET.fromstring(sitemap_text)
    sitemap_ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    sitemap_locs = [
        node.text.strip()
        for node in sitemap_root.findall(f"{sitemap_ns}url/{sitemap_ns}loc")
        if node.text and node.text.strip()
    ]
except ET.ParseError as exc:
    sitemap_locs = []
    errors.append(f"sitemap.xml: invalid XML: {exc}")

if len(sitemap_locs) != len(set(sitemap_locs)):
    errors.append("sitemap.xml: duplicate URL entries")

sitemap_loc_set = set(sitemap_locs)

# Deliberate discovery exclusion retained from the site's earlier indexing decision.
sitemap_excluded_publications = {
    "/publications/intellectual-economy.html",
}
stale_sitemap_exclusions = sorted(sitemap_excluded_publications - expected_paths)
if stale_sitemap_exclusions:
    errors.append(
        "sitemap.xml: exclusion no longer matches an indexed publication: "
        + ", ".join(stale_sitemap_exclusions)
    )

missing_sitemap_publications = [
    f"https://xn--80alhhq.xn--p1ai{path}"
    for path in index_paths
    if path not in sitemap_excluded_publications
    and f"https://xn--80alhhq.xn--p1ai{path}" not in sitemap_loc_set
]
if missing_sitemap_publications:
    errors.append(
        "sitemap.xml: indexed publications missing from sitemap: "
        + ", ".join(missing_sitemap_publications)
    )

unexpected_sitemap_exclusions = [
    f"https://xn--80alhhq.xn--p1ai{path}"
    for path in sitemap_excluded_publications
    if f"https://xn--80alhhq.xn--p1ai{path}" in sitemap_loc_set
]
if unexpected_sitemap_exclusions:
    errors.append(
        "sitemap.xml: intentionally excluded publications unexpectedly included: "
        + ", ".join(unexpected_sitemap_exclusions)
    )

sitemap_url = "https://xn--80alhhq.xn--p1ai/publications/directions.html"
if sitemap_url not in sitemap_loc_set:
    errors.append("sitemap.xml: analytical directions URL missing")

if errors:
    print("PUBLICATION GRAPH: FAIL")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print("PUBLICATION GRAPH: PASS")
print(f"- indexed publications: {len(index_paths)}")
print(f"- classified publications: {len(classified)}")
print(f"- analytical groups: {', '.join(sorted(allowed_groups))}")
print("- directions map: verified")
print("- direction links: verified")
print("- filtered entry points: verified")
print("- filtered query handling: verified")
print("- publication context blocks: verified")
print("- related-material links: verified")
print("- sitemap publication URLs: verified (one intentional exclusion)")
print("- sitemap directions URL: verified")
print("- canonical + Article JSON-LD: verified")
