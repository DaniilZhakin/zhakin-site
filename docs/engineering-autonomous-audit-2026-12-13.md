# Engineering audit — 13 December 2026

**Repository:** `DaniilZhakin/zhakin-site`  
**Base:** `main` at `4e0aa75454bd972fb65cb73a82b7842ab35895bd`  
**Scope:** read-only repository structure and source inspection; no production or runtime changes.  
**Related task:** GitHub Issue #229.

## Executive summary

The repository is a static, HTML/CSS/JavaScript website with a substantial set of GitHub Actions workflows and focused Node/Python regression tests. The current review found existing work in progress for SEO monitoring, mobile navigation, the Trade Control Center and other subsystems. The safest next step is to avoid broad refactoring and close the highest-evidence operational gaps one at a time.

This audit is a source-level review, not a full browser, device, penetration, dependency or production performance assessment. No iPhone visual acceptance is claimed.

## Repository observations

- Default branch is `main`; audited HEAD: `4e0aa75454bd972fb65cb73a82b7842ab35895bd`.
- Recursive Git tree contains 366 tracked paths.
- The root contains the static site pages, shared CSS/assets, `scripts/`, `tests/`, monitoring data and reports, and dedicated project areas.
- The root tree contains 25 GitHub Actions workflow files under `.github/workflows/` (counted from the audited tree).
- Focused automated checks exist for account interface, expert-centre pages, asset valuation, mobile navigation CSS, keyboard skip links, office interface, favicon assets, wallet prototype and other components.
- The root has no `package.json` in the audited tree; therefore a single repository-wide npm build/lint command was not identified from the root manifest.
- The homepage includes a Russian document language, viewport declaration, canonical URL, Open Graph/Twitter metadata, JSON-LD graph, a keyboard skip link and a focusable main landmark.
- `robots.txt` allows crawling and declares the sitemap.
- The sitemap includes legal/privacy/disclaimer pages whose recorded `lastmod` is 2026-09-29; this is a review signal, not proof that their contents are incorrect.

## Prioritized work register

| Priority | Finding / workstream | Evidence | Impact | Risk | Effort | Recommendation |
|---|---|---|---|---|---|---|
| P1 | Confirm and address the persistent response-time anomaly for `/publications/capital-requires-proof.html` | Existing monitoring checkpoint reports repeated 576–746 ms samples; open PR #222 addresses homepage anomaly confirmation, not this publication route | High | Low–Medium | Medium | Collect fresh independent samples, inspect page assets and delivery path, then propose a narrowly scoped fix with before/after evidence |
| P1 | Complete physical mobile QA and reconcile navigation fixes | Existing mobile-navigation regression tests are source-level; PR #145/#136 cover related mobile navigation work and still require device review | High | Low | Medium | Test Safari on a real iPhone at narrow viewport sizes, with menu open/close, touch scrolling, safe-area and keyboard behavior; do not mark accepted before this |
| P1 | Review privacy, legal and investment-disclaimer content | Sitemap records 2026-09-29 as last modification for these pages | High | High | Medium–High | Route content to owner/legal review; do not autonomously rewrite legal claims |
| P2 | Improve resilience of UN Comtrade data acquisition | Existing PR #217 records HTTP 429 on the bounded live dry-run; no data was collected in that run | Medium–High | Medium | Medium | Keep live ingestion disabled; evaluate documented backoff/rate-limit handling and an approved alternate execution window before any new live test |
| P2 | Complete independent review of deal-scoped geography controls | PR #228 contains the correction; PR #226 still contains superseded global-IR-block wording and must not be merged alone | High | High | Medium | Review PR #228 as the authoritative correction; preserve Iran in global geography and keep exclusions deal-scoped |

## Open-work collision check

The following open work was visible during the audit and must not be duplicated:

- **PR #228:** deal-scoped geography exclusion correction; Draft. This is the authoritative correction for the Iran-scope issue.
- **PR #226:** Trade Control Center prototype; Draft; contains superseded global-IR-block wording and must not be merged separately.
- **PR #222:** homepage latency anomaly confirmation; Draft.
- **PR #217:** bounded UN Comtrade dry-run; the recorded live request was blocked by HTTP 429.
- **PR #145 / #136:** mobile navigation fixes; physical iPhone Safari review remains a separate acceptance gate.
- **PR #170:** OFFICE management interface prototype; static concept, not a live task system.

## Validation boundaries

- Source and Git tree inspection completed against the audited `main` SHA above.
- Existing test files and workflow definitions were inspected selectively.
- This session's GitHub connector does not provide a repository shell, so local Node/Python test commands were **not executed** here.
- No browser rendering, Lighthouse run, real-device iPhone QA, external security scan, dependency audit, production request sampling or legal review was performed as part of this document.
- No production files, secrets, DNS, deployment configuration, integrations or live data were changed.

## Recommended execution sequence

1. Obtain fresh read-only timing samples for the identified publication route and isolate the bottleneck.
2. Complete physical iPhone Safari QA for the existing mobile-navigation work.
3. Send legal/privacy/disclaimer pages to qualified human review.
4. Review and resolve the PR #228 / #226 dependency and wording boundary before either is merged.
5. Revisit the UN Comtrade rate-limit route only with bounded, non-publishing validation.

## Operating invariants

- Work on isolated feature branches and open reviewable PRs.
- Never push directly to `main`, merge PRs or deploy without explicit maintainer authorization.
- Preserve the graphite / deep emerald / gold brand.
- Keep separate project areas separate.
- Iran remains in global geography reference data; any exclusion applies only to the explicitly designated individual deal.
- Do not claim checks, device acceptance or production outcomes that were not actually observed.
