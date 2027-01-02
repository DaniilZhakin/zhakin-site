# SEO 2.4 — Robots Layer

Last reviewed: 2027-01-02

## Objective

Maintain an automated crawler and indexability integrity guard without changing the established production information architecture.

## Implemented

GitHub Actions workflow: `.github/workflows/seo-robots-audit.yml`

The guard runs on pushes to `main`, on its configured weekly schedule, and manually through GitHub Actions. Pull requests affecting the robots policy, sitemap, monitored routes, or relevant tests also trigger validation.

## Controls

### 1. robots.txt

Verifies the production crawler policy:

- `User-agent: *`
- `Allow: /`
- production sitemap declaration.

### 2. Sitemap

The current repository sitemap contains 68 public URL entries. The guard verifies that:

- sitemap URLs are unique and use the production host;
- required public pages are represented;
- core and publication routes remain covered;
- internal workspaces are excluded from the public sitemap.

### 3. Canonical and indexability

Public sitemap pages are expected to expose a self-consistent canonical URL and must not return an unintended `noindex` or `X-Robots-Tag: noindex` signal.

The following internal workspaces are intentionally non-indexable and must remain outside the public sitemap:

| Route | Robots directive | Rationale |
| --- | --- | --- |
| `/office.html` | `noindex,follow` | Internal management workspace concept |
| `/centers/analytical/asset-dashboard.html` | `noindex,follow` | Browser-local analytical workspace |
| `/prototypes/itg-control-center/index.html` | `noindex,nofollow,noarchive` | Synthetic-only product prototype |

These exclusions are deliberate. They must not be removed merely to silence Search Console's **Excluded by ‘noindex’** classification. If any route becomes a public content destination, its indexing policy must be reviewed explicitly before changing the directive.

### 4. Authority graph

Verifies the established `#person` and `#website` authority signals across the core and publication pages.

## Safety principle

This layer is a **guardian**, not an automatic content editor. It does not rewrite production pages, modify sitemap dates, or alter visible content. A failed check stops the workflow and surfaces the defect for review.

## Interpretation

Sitemap coverage, canonical validity, robots directives, and Google's actual index inclusion are different signals. A URL can be intentionally excluded by `noindex` without representing a public-page SEO defect. Search Console URL-level inspection remains the source for Google-specific indexing status.

## Result

Robots Layer 2.4 remains an automated integrity control. Public sitemap coverage and intentional internal workspace exclusions are documented and tested separately.
