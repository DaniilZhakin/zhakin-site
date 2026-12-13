# ZHAKIN Autonomous Site Operations Robot

**Status:** merged into `main` on 13 December 2026 (PR #231).
**Mode:** read-only production audit, daily schedule, manual dispatch, evidence artifact, deduplicated incident issue.
**Production mutations:** disabled.

## What the robot actually does

1. Fetches the public `robots.txt` and sitemap.
2. Validates sitemap XML, URL uniqueness and same-host scope.
3. Checks up to 100 HTML routes listed in the sitemap, using four concurrent read-only requests.
4. Records HTTP status, response time, canonical URL, noindex directives and JSON-LD presence.
5. Writes machine-readable JSON and a human-readable Markdown report.
6. Uploads a 30-day GitHub Actions artifact.
7. If critical checks fail, creates one incident issue or comments on the existing open incident instead of flooding the tracker.

## Schedule and activation

- Scheduled daily at 07:23 UTC on `main`.
- Can be started manually through GitHub Actions.
- Unit tests and PR CI passed before merge.
- A production run and its artifact still need to be observed before the robot is described as operational.

## Safety boundaries

- No writes to the production website.
- No deployment, DNS, Cloudflare, Wallet, trading or financial operations.
- No automatic code repair or merge.
- Reports distinguish failed checks from warnings.
- All incidents remain reviewable by a human maintainer.

## Acceptance criteria

- Unit tests pass.
- Workflow permissions remain least-privilege.
- A manual or scheduled run produces an artifact.
- A deliberately induced test failure is verified in a non-production test, not by damaging the live site.
- Only after the first successful production run is the robot described as operational.

## Coordination

The separate `ZHAKIN COMMAND AI` coordinator is being developed to observe the health and freshness of the existing automation workflows. It does not replace this audit robot or dispatch other workflows.
