# ZHAKIN INTERNATIONAL TRADE MONITORING 1.0
## Architecture decision and implementation gates

**Status:** Architecture proposal; isolated from production  
**Date:** 2026-11-30  
**Repository baseline:** `main` at `f025162dc80e008dc7390e43ded5f807ffb64f66`  
**Upstream:** UN Comtrade Public API  
**Current capability (2026-12-08):** A bounded, sequential, read-only dry-run collector is implemented in `scripts/collect-un-comtrade-dry-run.cjs`, with captured official Australia 2023 response fixtures and deterministic regression tests. It performs no persistence or publication. PR #212 delivered the collector and was merged after synchronization and successful CI. The separate live smoke workflow in Draft PR #217 remains blocked by HTTP 429 on the first Preview request; no retry, ingestion, ledger, schedule, or public dashboard is enabled.

## 1. Decision

Build the trade monitor as a separate source pipeline alongside the existing analytical-monitoring refresh. Do not extend the current CBR / World Bank scheduled job in-place. Do not write UN Comtrade values into the existing public observations catalog until the dedicated pipeline passes the gates in this document.

The first deliverable is a reproducible, dry-run collector and a source-vintage ledger. Public rendering is a later, separately reviewed change.

## 2. Repository facts observed

- `scripts/parse-un-comtrade-preview.cjs` validates a single aggregate Preview response against matching `getMetadata` and `getDA` records. It requires an exact dataset identity, classification, currency and valuation metadata, record count, signed 32-bit checksum, release timestamps, and explicit `isAggregate` / `isReported` flags.
- `parseComtradeApiJson()` preserves 17-digit `datasetCode` values as decimal strings before JSON parsing.
- The parser returns `publishable: false`; it does not fetch, write, or publish.
- `scripts/fetch-analytical-observations.cjs` and `scripts/append-analytical-history.cjs` currently feed the existing CBR and World Bank monitoring snapshot/history.
- `.github/workflows/analytical-monitoring-refresh.yml` runs on weekdays and writes only those existing snapshot/history files. The trade collector must have its own workflow, concurrency group, permissions, and output paths.
- `data/analytical-monitoring/indicators.json` already defines trade exports, imports, balance and concentration indicators, but catalog definitions do not establish that any specific UN Comtrade query is ready for production.

## 3. Scope for 1.0

### In scope
1. A narrowly bounded set of reporter / period / partner / flow / commodity queries selected only after live coverage and quota checks.
2. Separate export and import series, with explicit valuation and currency metadata.
3. Exact query identity and classification lineage.
4. A source-vintage ledger that can distinguish first release, subsequent source revision, and repeated retrieval of an unchanged vintage.
5. Dry-run collection, validation summaries, and machine-readable rejection reasons.
6. A later public dashboard with dated tables and charts, after the data gate is approved.

### Out of scope for the first release
- All-country / all-commodity ingestion.
- High-frequency or real-time claims.
- Forecasts, estimates, inferred missing values, or synthetic observations.
- Silent replacement of historical observations.
- Automatic publication from an unreviewed API response.
- Derived trade balance or concentration metrics until comparability and completeness rules are implemented.

## 4. Data identity and provenance contract

Every accepted observation must carry the following dimensions. These fields are not optional display metadata; they define the series identity and reproducibility boundary.

| Field | Requirement |
|---|---|
| `reporter_code` | UN Comtrade reporter numeric code and resolved ISO3/name where available |
| `partner_code` | Exact partner code; World (0) must remain distinguishable from named partners |
| `period` | Exact source period; never infer monthly from annual |
| `frequency_code` | Source frequency code |
| `type_code` | Goods/services or other dataset type code |
| `flow_code` | Export/import/re-export/re-import as returned by the source |
| `commodity_code` | Exact requested code and level; TOTAL must not be presented as an HS chapter |
| `classification_search_code` | User/API classification selector |
| `classification_code` | Actual classification returned by the dataset |
| `primary_value` | Original numeric value, validated as finite and non-negative where appropriate |
| `currency` | ISO 4217 currency supplied by matching metadata |
| `conversion_factor` | Preserve source conversion factor; never apply it implicitly |
| `valuation_basis` | FOB/CIF or source-provided basis; do not combine incompatible bases |
| `is_aggregate`, `is_reported` | Preserve source flags without reinterpretation |
| `dataset_code` | Exact decimal string, never a JavaScript Number |
| `total_records`, `dataset_checksum` | Preserve availability metadata; checksum is signed 32-bit |
| `first_released`, `last_released` | Source release window |
| `publication_date` | Metadata publication timestamp |
| `retrieved_at` | UTC timestamp of this collector run |
| `source_url` | Canonical request URL with the complete query identity |
| `validation_status` | Explicit accepted / rejected / quarantined state and reason |

The immutable observation key must include the complete query identity, source period, actual classification, dataset vintage and record identity. A new `datasetCode` or checksum for an otherwise identical query is a new vintage, not an overwrite.

## 5. Release and revision model

Maintain two logical layers:

1. **Observation ledger (append-only):** one row per accepted observation per source vintage. Re-fetching an identical vintage must be idempotent. A changed value under a new vintage is appended, not substituted.
2. **Current view (derived):** a deterministic projection selecting the latest eligible vintage for each complete series key. It must be rebuildable from the ledger and must expose the selected vintage and selection timestamp.

Do not treat `lastReleased` alone as a unique vintage. Use the exact `datasetCode` string plus checksum and query identity. If a source changes content without changing its advertised vintage identifiers, quarantine the run and raise a provenance anomaly rather than silently mutating prior rows.

## 6. Query selection and API operations

The initial production scope is deliberately undecided. Before choosing countries, commodity groups, and monthly/annual frequency, run a read-only coverage study against the official API:

- Check `getDA` availability for each candidate reporter-period-frequency-classification combination.
- Check `getMetadata` and its publication note for the same dataset identity.
- Probe representative Preview queries for each intended flow and commodity scope.
- Record returned count, record count, currency, classification, valuation basis, release dates, and API errors.
- Verify pagination / maximum result behavior for any query that returns multiple rows; a one-row Preview aggregate is not evidence that a full partner or commodity breakdown is complete.
- Establish documented request limits and a conservative retry/backoff policy from current official API documentation before scheduling.
- Do not use the captured Australia 2023 World / TOTAL export response as a representative current trade series. It is a valid parser fixture and a historical aggregate sample only.

No API quota, coverage, freshness, or release schedule is assumed by this architecture document.



## 6.1 Official API constraints verified on 2026-11-30

The official UN Comtrade API reference and Help Center were reviewed during Phase A planning:

- Public Preview requires no subscription key but is limited to **500 records**. It is a preview surface, not a complete extraction mechanism.
- Preview supports at most one period and one commodity code per request; annual and monthly frequency are distinct path parameters.
- Public API includes Preview, data availability, releases and reference-list endpoints. The official API catalog distinguishes this from keyed data extraction and bulk products.
- Official Help Center guidance describes authenticated Download limits separately from Preview (up to 100,000 records per request for a free account, subject to account and API quota conditions); premium delivery/bulk options have separate terms.
- The Preview API can return a rate-limit response. Official guidance recommends account/API access rather than repeatedly retrying or automating UI scraping.
- API quotas and rate limits may be adjusted. The collector must use a conservative request budget and handle 429 responses; do not hard-code an assumed stable requests-per-second quota.

Official references:
- API reference: https://comtrade.un.org/en/api-docs
- Russian API reference: https://comtrade.un.org/ru/api-docs
- Data preview and 500-record limitation: https://uncomtrade.org/docs/what-is-data-preview/
- Data extraction modes and account limits: https://uncomtrade.org/docs/data/
- Fair usage policy: https://uncomtrade.org/docs/policy-on-comtrade-data-use/

**Architecture consequence:** the current no-key Preview parser is useful for contract validation and bounded samples only. It is not the production ingestion transport. Phase A must compare the intended query scope with the currently available authenticated API products and account entitlements. No subscription key or credential should be added to the repository; if a key is later required, it must be stored as a GitHub Actions secret and used only by a least-privilege collector job.



## 6.2 Phase A live endpoint probes (2026-11-30; read-only)

The following official endpoint responses were fetched directly for contract and availability checks. These are validation samples, not approved production observations.

| Probe | Result |
|---|---|
| Australia, annual 2023, HS | `getDA` and `getMetadata` each returned one matching dataset; actual classification H6; currency AUD; export valuation FOB; import valuation CIF/FOB; 678,496 source records; release date 2024-02-07 |
| Australia, monthly 2025-01, HS | `getDA` returned one dataset with 287,103 records; actual classification H6; release window 2025-05-01 through 2025-09-08 |
| Australia, monthly 2025-01 exports, World / TOTAL | Preview returned one aggregate row; primary value 25,941,233,342.162; `isAggregate=true`, `isReported=false` |
| Australia, monthly 2025-01 imports, World / TOTAL | Preview returned one aggregate row; primary value 24,312,952,768.426; `isAggregate=true`, `isReported=false` |
| China, monthly 2025-01, HS | `getDA` and `getMetadata` both returned `count=0`; this query is unavailable in the tested public dataset response and must not be filled or inferred |

### Revision-history finding

For Australia January 2025, `getMetadata` returned **three publication notes** for the same `datasetCode`: one first publication and two subsequent revisions. The `datasetCode` remained `30036202501202100` across those notes. The matching `getDA` response exposed one current checksum and a first/last release window.

This demonstrates that `datasetCode` is not, by itself, a unique revision identifier. It also reveals a deliberate fail-closed limitation in the current parser: it currently requires exactly one matching metadata note, so it will reject this valid multi-revision monthly dataset. Do not weaken that check by selecting an arbitrary array element.

Before monthly production ingestion, the parser must be extended to:
- validate every matching note's dataset identity and required fields;
- preserve the full ordered publication-note history, including `publicationNote`, `publicationDate` and source-provided short date;
- deterministically identify the latest note using parsed publication timestamps, with explicit handling of timestamp timezone ambiguity;
- reconcile the latest note with the `getDA` release window without assuming the timestamps share a timezone;
- treat the checksum as the checksum of the currently observed availability state, not as a historical checksum for each earlier note;
- store each collector snapshot's retrieved timestamp, current checksum, current release window and complete metadata-note array so later source revisions can be reconstructed from snapshots.

If a historical metadata note cannot be paired with a historical checksum / data payload, the system must state that limitation and must not claim a complete historical revision archive.



### Extended reporter availability screen — monthly 2025-01

A read-only `getDA/C/M/HS` probe was run for six additional reporters. It establishes dataset availability only, not Preview completeness or suitability for publication.

| Reporter | Code | `getDA` count | Source records | Actual classification | Last release |
|---|---:|---:|---:|---|---|
| United States | 842 | 1 | 575,079 | H6 | 2025-04-24 |
| Germany | 276 | 1 | 10,627,553 | H6 | 2026-11-17 |
| India | 699 | 1 | 684,905 | H6 | 2025-04-24 |
| Türkiye | 792 | 1 | 5,430,216 | H6 | 2026-11-04 |
| Brazil | 76 | 1 | 372,337 | H6 | 2026-01-17 |
| China | 156 | 0 | — | — | — |
| Russia | 643 | 0 | — | — | — |

Together with Australia (reporter 36), the tested month has availability for Australia, USA, Germany, India, Türkiye and Brazil; China and Russia returned no matching monthly HS dataset for this exact period/query. These are point-in-time endpoint results, not a permanent statement about country reporting behavior.

**Operational consequence:** Germany and Türkiye each have multi-million-record monthly datasets, far beyond the 500-row Preview ceiling. Even the smaller available datasets exceed the Preview limit. A complete monthly country dataset therefore cannot be assembled by treating Preview as a full export. The next implementation decision must compare authenticated Download/API options and their current quotas against the desired dataset size. No bulk download or paid subscription is assumed or initiated here.

### Phase A conclusion

Australia provides evidence that both annual and monthly aggregate Preview queries can be tested, and that monthly metadata may contain a revision sequence. China January 2025 was unavailable in the tested endpoint response. This small probe set is not sufficient to select the production country universe or assert complete coverage. The next coverage matrix should test multiple reporters and periods, but remain read-only and strictly request-budgeted.

## 6.3 Reporter-period filter verification — 2026-12-04 (read-only)

A second, narrowly scoped live check confirmed the exact filter syntax used by the official Python SDK and the behavior of the public endpoints. Requests were made directly to `https://comtradeapi.un.org`; no production observations were written.

| Endpoint | Query key / route form |
|---|---|
| Metadata | `/public/v1/getMetadata/C/A/HS?reporterCode={code}&period=2023` |
| Data availability | `/public/v1/getDa/C/A/HS?reportercode={code}&period=2023` |
| Preview | `/public/v1/preview/C/A/HS?reporterCode={code}&period=2023&partnerCode=0&flowCode=X&cmdCode=TOTAL` |

The metadata filter uses the SDK's `reporterCode` spelling. The availability endpoint uses `getDa` and lowercase `reportercode`. The tested endpoint responses demonstrate that these parameters are applied: each request returned exactly one matching dataset/preview record for each reporter, rather than an unfiltered catalog.

| Reporter | Code | Metadata count | Availability count | Preview count | datasetCode | totalRecords | Publication date |
|---|---:|---:|---:|---:|---|---:|---|
| Australia | 36 | 1 | 1 | 1 | 20036202301202100 | 678,496 | 2024-02-07 |
| China | 156 | 1 | 1 | 1 | 20156202301202100 | 832,183 | 2024-04-07 |
| India | 699 | 1 | 1 | 1 | 20699202301202100 | 1,550,723 | 2024-05-30 |

For all three reporters, metadata and availability returned the same datasetCode and classification H6. Metadata supplied currency, conversion factors and valuation basis; availability supplied record count, signed checksum and release timestamps. The preview aggregate rows carried `isAggregate=true` and `isReported=false`. These flags must be retained as source provenance; an aggregate preview must not be described as an unqualified reporter-reported record.

**Interpretation limits:** these are three annual reporter / World / TOTAL aggregate probes, not evidence of complete partner- or commodity-level extraction. The 2023 publication vintages date from 2024 and are not current-to-today observations. Preview values are expressed in current USD, while the source metadata retains reporter currency and conversion factors. Import/export valuation differences (CIF versus FOB) remain material; do not calculate or present an unqualified trade balance from these values.

**Implementation status (updated 2026-12-08):** the bounded three-request, sequential, read-only collector, exact SDK-compatible URL assertions, and captured official Australia 2023 response fixture were delivered by PR #212. GitHub confirms PR #212 was merged; its reported CI run #265 passed both `valuation-calculator` and `analytical-source-smoke`, including the collector tests. The collector remains a dry-run only: it does not write a ledger, modify published observations, schedule collection, or enable a dashboard.

A separate bounded live smoke attempt is tracked in Draft PR #217. Its deterministic collector tests passed 10/10, but the live step failed at the first Preview request with HTTP 429. The workflow correctly stopped without retrying; no candidate was collected and no writes or publication occurred. This is an API rate-limit block, not a successful live validation. Do not rerun until a permitted request window or approved access route is established.


## 7. Pipeline boundaries

Proposed future flow:

`query registry → API fetch (read-only) → raw response capture → lossless JSON boundary → parser → identity & vintage validation → quality gate → append-only ledger → deterministic current view → dashboard`

Each stage must have a separately testable contract. The fetch layer must not write directly to public files. The parser must remain pure. The ledger writer must reject unvalidated candidates. Dashboard code must consume only the derived current view and display source period, release vintage and retrieval time.

### Failure behavior
- API timeout / 429 / 5xx: bounded retry with backoff; no partial publication.
- API error envelope or malformed JSON: reject run.
- Missing metadata / availability match: quarantine candidate.
- Query identity or classification drift: quarantine candidate.
- Currency / valuation mismatch within a comparison: keep series separate; do not calculate a combined total.
- Duplicate unchanged vintage: idempotent no-op.
- New vintage with changed value: append and mark revision.
- Incomplete pagination or record count: no completeness claim; reject aggregate publication.

## 8. Security and operations

- Dedicated GitHub Actions workflow, separate from the existing analytical refresh.
- Read-only API access; no API key or secret is required for the public endpoint unless official requirements change.
- Least-privilege workflow permissions. Start with `contents: read`; grant write permission only to the isolated ledger-writing job after the dry-run gate.
- Workflow concurrency must prevent overlapping writes.
- Explicit timeout, bounded retry, response-size guard, and request-count budget.
- No user-submitted data or private account data is sent to UN Comtrade.
- No secrets, tokens, or full environment dumps in logs.
- Production deployment and public publication remain disabled until explicit approval.

## 9. Implementation phases and acceptance gates

### Phase A — Coverage and contract (partially completed; further scope required)
- Build a read-only query matrix for a small candidate set.
- Confirm monthly versus annual availability, classifications, flows, currency, valuation and record-count behavior.
- Produce a machine-readable coverage report; no production writes.

**Gate A:** every candidate query has matching Preview / metadata / availability evidence, documented pagination semantics, and a declared completeness boundary.

### Phase B — Dry-run collector (implemented in bounded form; live smoke blocked)
- Implement a separate collector with request budget and retry policy.
- Capture raw response fixtures (redacted only if necessary; public trade data itself is not private).
- Validate every candidate using the existing pure parser or a versioned extension.
- Emit accepted / rejected counts and reasons without writing production observations.

**Gate B:** deterministic tests for valid, malformed, mismatched, revised, duplicate, partial and rate-limited cases; live dry-run succeeds without public data mutation.

### Phase C — Append-only ledger
- Add a dedicated trade data directory and schema; do not mix trade vintages into CBR / World Bank history.
- Add idempotent ledger writer and rebuildable current view.
- Add integrity tests for duplicate keys, vintage transitions, currency, valuation and classification changes.

**Gate C:** replaying the same captured responses yields no additional rows; a changed vintage appends exactly the expected rows; prior vintages remain unchanged.

### Phase D — Dashboard and publication
- Build a separate trade-monitor page or section with source filters, period coverage, exports/imports, charts and sortable tables.
- Show data freshness, source vintage, currency, valuation basis, classification and caveats beside every visual.
- Mobile-first review on iPhone and desktop before merge.

**Gate D:** automated tests and CI pass on current PR HEAD; manual visual acceptance on iPhone and desktop; only then may publication be enabled.

## 10. Initial dashboard metrics (after data gate)

- Export value and import value, shown as separate series.
- Year-on-year / month-on-month change only when periods are comparable and the denominator is non-zero.
- Partner and commodity composition only when the requested dataset is complete for the declared universe.
- Trade balance only when exports and imports align on reporter, period, classification, commodity universe, currency and valuation comparability.
- No ranking, concentration index, or share chart without explicit universe and missing-data treatment.

## 11. Explicit non-goals and current status

This document does not enable ingestion, scheduling, storage, or publication. It does not assert that a candidate country / commodity query is available, complete, or current. It defines the evidence required before implementation proceeds.

**Current status (2026-12-08):** parser and bounded collector are validated against captured official AUS 2023 responses; PR #212 is merged and its deterministic CI passed. The live Preview smoke remains unverified because GitHub-hosted execution received HTTP 429. Phase A has a limited reporter/period evidence set, not a production coverage matrix. No append-only ledger, scheduled ingestion, current-view projection, or public dashboard is implemented. The next safe action is to complete the documented coverage and access/quota assessment, then obtain a successful, explicitly bounded live dry-run before proposing any persistence or publication stage.
