# SEO 3.6 — Canonical Homepage Link Hygiene

**Date:** 2026-12-14  
**Scope:** Internal links to the homepage canonical URL  
**Status:** Implemented on a review branch; not merged or deployed.

## Production observations

A live read-only inspection of the production site established:

- `robots.txt` allows crawling and advertises the production sitemap.
- `sitemap.xml` returns 68 URLs.
- All 68 sitemap URLs returned the same final URL as requested during this inspection.
- All 68 sitemap URLs exposed a self-referencing canonical URL.
- No `noindex` directive was surfaced in the inspected page metadata or HTML for those sitemap URLs.
- Common host/protocol variants `http://` and `www.` redirect to the canonical HTTPS non-www homepage.
- `/index.html` resolves separately but declares the homepage `/` as its canonical URL. This is a legitimate alternate URL, not a reason to index both copies.

These observations are a point-in-time external crawl. They do not prove that Google has processed the changes or that every URL in Search Console is affected by this issue.

## Defect addressed

Several internal navigation links and structured project registries linked to the homepage through `index.html` or `/index.html#...`, even though the canonical homepage is `/`.

That pattern can repeatedly expose the non-canonical `/index.html` variant to crawlers and create avoidable canonical consolidation signals.

## Changes in this review branch

- Repointed homepage and homepage-anchor navigation links in `projects.html`, `intelligence.html`, and `institutional.html` to `/` and `/#...`.
- Repointed homepage references in `data/projects.json`, `data/platform-graph.json`, and `data/institutional-registry.json` to the canonical root path.
- Left the canonical tags, sitemap, robots policy, page content, and all non-homepage `index.html` routes unchanged.

## Why noindex and sitemap were not changed

The live sitemap pages currently show self-canonical URLs and no observed noindex signal. Applying noindex globally or removing canonical tags would be unsafe. Search Console's specific excluded URL rows are still required to determine whether any separate noindex URLs are intentional technical pages or accidental public-page restrictions.

## Verification required after review

1. Run repository CI and inspect the changed-file diff.
2. Confirm internal navigation no longer links to `/index.html` for the homepage.
3. After merge/deploy, re-crawl the changed pages and verify the canonical root links.
4. In Google Search Console, inspect the exact URL samples under:
   - Alternate page with proper canonical tag;
   - Crawled — currently not indexed;
   - Excluded by `noindex` tag.
5. Request validation only for groups whose underlying URLs have been checked and corrected.

**Important:** This change reduces avoidable internal links to a known canonical alternate. It does not guarantee indexing; Google retains final control over canonical selection and indexing.
