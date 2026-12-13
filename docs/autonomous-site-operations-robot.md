# ZHAKIN Autonomous Site Operations Robot

**Status:** implementation proposal in an isolated feature branch; not yet active on the default branch.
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

- Scheduled daily at 07:23 UTC after the workflow is merged into `main`.
- Can be started manually through GitHub Actions after merge.
- Pull request checks validate the script and workflow before merge.
- The schedule is not active while this workflow exists only on a feature branch.

## Safety boundaries

- No writes to the production website.
- No deployment, DNS, Cloudflare, secrets, permissions, Wallet, trading or financial operations.
- No automatic code repair or merge.
- Reports distinguish failed checks from warnings.
- All incidents remain reviewable by a human maintainer.

## Acceptance criteria

- Unit tests pass.
- Workflow syntax and permissions are reviewed.
- A manual run after merge produces an artifact.
- A deliberately induced test failure is verified in a non-production test, not by damaging the live site.
- Only after the first successful scheduled run is the robot described as operational.
