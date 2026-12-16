# ZHAKIN Autonomous Site Operations Robot

**Status:** merged into `main` on 13 December 2026 (PR #231).
**Coordinator:** ZHAKIN COMMAND AI merged into `main` on 13 December 2026 (PR #232).
**Mode:** read-only production audit, scheduled monitoring, evidence artifacts and human-reviewed incident escalation.
**Production mutations:** disabled.

## What the audit robot does

1. Fetches the public `robots.txt` and sitemap.
2. Validates sitemap XML, URL uniqueness and same-host scope.
3. Checks up to 100 HTML routes listed in the sitemap, using four concurrent read-only requests.
4. Records HTTP status, response time, canonical URL, noindex directives and JSON-LD presence.
5. Writes machine-readable JSON and a human-readable Markdown report.
6. Uploads a 30-day GitHub Actions artifact.
7. If critical checks fail, creates one incident issue or comments on the existing open incident instead of flooding the tracker.

## Production acceptance evidence — 16 December 2026

The first production runs and their artifacts have now been inspected. The previous “first runs pending” state is superseded by this evidence.

### Autonomous site audit

- Workflow run: [49706247740](https://github.com/DaniilZhakin/zhakin-site/actions/runs/49706247740).
- Artifact: `zhakin-autonomous-site-audit` (inspected).
- Generated: 2026-12-16 03:00:16 UTC.
- Scope: 68 sitemap pages checked.
- Result: 63 OK, 7 WARNING, 0 FAILED.
- Response time: 284.9 ms average; 494 ms maximum.
- `robots.txt` and sitemap passed; sitemap contained 68 unique same-host URLs.
- All 68 pages were available and had valid canonical/indexability signals.
- 61 pages had JSON-LD. Seven pages lacked JSON-LD: `/centers/`, `/centers/analytical/monitoring.html`, `/centers/asset-valuation/`, `/investment-disclaimer.html`, `/legal.html`, `/privacy.html`, and `/wallet.html`.
- The seven JSON-LD findings are warnings, not HTTP failures or indexing directives. No production content was changed.

### ZHAKIN COMMAND AI coordinator

- Workflow run: [49708004958](https://github.com/DaniilZhakin/zhakin-site/actions/runs/49708004958).
- Artifact: `zhak-command-ai-robot-status` (inspected).
- Generated: 2026-12-16 03:12:40 UTC.
- Result: 11 registered workflows observed; 11 HEALTHY, 0 warnings, 0 critical.
- The coordinator checks workflow registration/enabled state and latest run metadata. Its HEALTHY state is an observation of the latest available workflow result, not proof that every workflow has a recurring schedule or is independently autonomous.
- Six workflows have recurring schedules in the inspected registry. Five integrity workflows are event-triggered and have no recurring schedule configured.
- The coordinator is read-only. It does not dispatch or modify workflows, create issues, edit code, merge pull requests or deploy the site. It does not replace the production audit robot.

## Schedule and operating model

- Audit robot: daily at 07:23 UTC on `main`.
- ZHAKIN COMMAND AI coordinator: daily at 07:47 UTC on `main`.
- Both workflows are registered and enabled.
- Scheduled workflow results and their evidence artifacts must be reviewed separately; a successful workflow execution does not by itself establish the correctness of every monitored subsystem.

## SEO recovery evidence

The 16 December SEO trend artifact reports a 99.0/100 HEALTHY score, 68/68 available pages, 68/68 canonical signals, 61 JSON-LD pages, zero noindex pages, stable trend and no detected persistent anomalies or active incidents. Automated recovery verification passed robots.txt, sitemap, sitemap coverage, page SEO signals and structured-data checks; it records the seven JSON-LD omissions as non-blocking warnings. The recovery orchestrator selected `NONE` because production verification was healthy.

## Safety boundaries

- No writes to the production website by the audit robot or coordinator.
- No DNS, Cloudflare, Wallet, trading or financial operations.
- No automatic code repair or merge.
- Reports distinguish failed checks from warnings.
- All incidents remain reviewable by a human maintainer.
- The audit robot may create/update one GitHub incident issue only when critical production checks fail.
- SEO recovery automation is limited to deterministic monitoring/recovery artifacts and verification reruns; production HTML/content, publication text, canonical targets, robots.txt and sitemap content are not automatically modified.

## Acceptance criteria and remaining validation

- Unit tests pass.
- Workflow permissions remain least-privilege.
- Each robot completes a production run and produces its expected artifact — **evidence inspected on 16 December 2026**.
- Audit findings are recorded above, including all seven non-blocking JSON-LD warnings.
- A deliberately induced failure is verified only in a non-production test, not by damaging the live site.
- Recurring schedules are distinguished from event-triggered integrity checks; event-triggered workflows are not described as daily autonomous robots.
- Operational status is based on inspected production evidence and remains subject to continued scheduled-run monitoring.
