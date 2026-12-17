# ZHAKIN Autonomous Site Operations Robot

**Status:** production audit robot and ZHAKIN COMMAND AI coordinator are merged into `main`.
**Mode:** scheduled, read-only monitoring with evidence artifacts and human-reviewed incident escalation.
**Production mutations:** disabled for the audit robot and coordinator.

## What the audit robot does

1. Fetches the public `robots.txt` and sitemap.
2. Validates sitemap XML, URL uniqueness and same-host scope.
3. Checks sitemap routes using bounded concurrent read-only requests.
4. Records HTTP status, response time, canonical URL, noindex directives and JSON-LD presence.
5. Writes machine-readable and human-readable evidence reports.
6. Uploads a 30-day GitHub Actions artifact.
7. Escalates critical checks for human review without attempting automatic production repairs.

## Production acceptance evidence

### Autonomous site audit

- Latest inspected scheduled run: [49867661762](https://github.com/DaniilZhakin/zhakin-site/actions/runs/49867661762), 16 December 2026.
- Previous inspected artifact: [49706247740](https://github.com/DaniilZhakin/zhakin-site/actions/runs/49706247740), 16 December 2026.
- The 16 December audit checked 68 sitemap pages: 63 OK, 7 non-blocking warnings, 0 failed.
- All 68 pages were available and had valid canonical/indexability signals.
- The audit is read-only; it does not change production HTML, canonical tags, robots.txt or sitemap content.

### ZHAKIN COMMAND AI coordinator

- Latest inspected coordinator run: [49871243881](https://github.com/DaniilZhakin/zhakin-site/actions/runs/49871243881), 16 December 2026.
- The coordinator observes workflow registration, enabled state and latest run metadata.
- Its HEALTHY result describes observed workflow state; it does not prove that every workflow has its own recurring schedule.
- The coordinator is read-only. It does not dispatch or modify workflows, create issues, edit code, merge pull requests or deploy the site.

## Current SEO production verification — 17 December 2026

Latest successful production snapshot: **17 December 2026, 10:34:32 UTC**.

- Health: **100.0/100 — HEALTHY**.
- Trend: **STABLE**; no regression detected.
- `robots.txt`: PASS.
- Sitemap: 68 unique same-host URLs; coverage PASS.
- Availability: 68/68 pages.
- Canonical signals: 68/68 pages.
- Noindex pages: 0.
- Average response time: 67.9 ms; maximum: 318 ms.
- Recovery verification: stable; 0 failed checks.

### Structured-data policy

JSON-LD is advisory metadata, not an indexing directive or universal page requirement.

The shared route-aware policy recommends structured data for three Expert Center routes:
- `/centers/`
- `/centers/analytical/monitoring.html`
- `/centers/asset-valuation/`

The latest verification found no JSON-LD on these three recommended routes. Four other omissions — investment disclaimer, legal, privacy and Wallet prototype pages — are optional and are not treated as route-level warnings. Neither category constitutes an HTTP or indexability failure.

The shared policy is implemented in `intelligence/seo_schema_policy.py` and is used by the autonomous audit, recovery verification and trend intelligence. Optional JSON-LD is excluded from the operational health score; its coverage remains separately visible for editorial/structured-data follow-up.

Evidence:
- [SEO Trend Intelligence run](https://github.com/DaniilZhakin/zhakin-site/actions/runs/50032753059) — SUCCESS.
- [SEO Recovery Verification run](https://github.com/DaniilZhakin/zhakin-site/actions/runs/50032654933) — production checks PASS.
- [SEO Recovery Orchestrator run](https://github.com/DaniilZhakin/zhakin-site/actions/runs/50032713445) — SUCCESS.
- [GitHub Pages deployment](https://github.com/DaniilZhakin/zhakin-site/actions/runs/50032801983) — SUCCESS.

## Schedule and operating model

- Autonomous site audit: daily at 07:23 UTC on `main`.
- ZHAKIN COMMAND AI coordinator: daily at 07:47 UTC on `main`.
- Scheduled results and evidence artifacts must be reviewed separately.
- Event-triggered integrity workflows must not be described as daily autonomous robots.

## Safety boundaries

- No writes to the production website by the audit robot or coordinator.
- No DNS, Cloudflare, Wallet, trading or financial operations.
- No automatic code repair or merge.
- Reports distinguish failed checks from advisory findings.
- Incidents remain reviewable by a human maintainer.
- SEO recovery automation is limited to deterministic monitoring/recovery artifacts and verification reruns; production HTML/content, publication text, canonical targets, robots.txt and sitemap content are not automatically modified.

## Acceptance criteria and remaining validation

- Unit tests pass.
- Workflow permissions remain least-privilege.
- Production runs produce inspectable evidence artifacts.
- A deliberately induced failure is verified only in a non-production test, not by damaging the live site.
- Recurring schedules are distinguished from event-triggered integrity checks.
- Operational status is based on inspected production evidence and remains subject to continued scheduled-run monitoring.
