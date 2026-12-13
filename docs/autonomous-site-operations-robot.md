# ZHAKIN Autonomous Site Operations Robot

**Status:** merged into `main` on 13 December 2026 (PR #231).
**Coordinator:** ZHAKIN COMMAND AI merged into `main` on 13 December 2026 (PR #232).
**Mode:** read-only production audit, daily schedule, manual dispatch, evidence artifact, deduplicated incident issue.
**Production mutations:** disabled.

## What the audit robot does

1. Fetches the public `robots.txt` and sitemap.
2. Validates sitemap XML, URL uniqueness and same-host scope.
3. Checks up to 100 HTML routes listed in the sitemap, using four concurrent read-only requests.
4. Records HTTP status, response time, canonical URL, noindex directives and JSON-LD presence.
5. Writes machine-readable JSON and a human-readable Markdown report.
6. Uploads a 30-day GitHub Actions artifact.
7. If critical checks fail, creates one incident issue or comments on the existing open incident instead of flooding the tracker.

## Schedule and current acceptance state

- Audit robot: daily at 07:23 UTC on `main`.
- ZHAKIN COMMAND AI coordinator: daily at 07:47 UTC on `main`.
- Both workflows are registered and have GitHub Actions state `active`.
- PR CI and unit tests passed before merge.
- The 13 December post-merge production deployment, SEO monitoring, SEO robots audit and SEO recovery verification all completed successfully.
- The first scheduled production runs of the two new robots are still pending; neither is declared operational until its own run and evidence artifact have been inspected.

## Coordinator scope

ZHAKIN COMMAND AI observes 11 explicitly registered workflows: their presence, enabled state, latest run result and freshness. It produces JSON/Markdown status artifacts and distinguishes healthy, stale, running/no-run, failed, disabled and missing states.

The coordinator is read-only. It does not dispatch or modify workflows, create issues, edit code, merge pull requests or deploy the site. It does not replace the production audit robot.

## Safety boundaries

- No writes to the production website by the audit robot.
- No DNS, Cloudflare, Wallet, trading or financial operations.
- No automatic code repair or merge.
- Reports distinguish failed checks from warnings.
- All incidents remain reviewable by a human maintainer.
- The audit robot may create/update one GitHub incident issue only when critical production checks fail.

## Acceptance criteria

- Unit tests pass.
- Workflow permissions remain least-privilege.
- Each robot completes a scheduled or manual production run and produces its expected artifact.
- The audit report is inspected for real production results.
- A deliberately induced test failure is verified in a non-production test, not by damaging the live site.
- Only after the first successful production run and artifact inspection is each robot described as operational.
