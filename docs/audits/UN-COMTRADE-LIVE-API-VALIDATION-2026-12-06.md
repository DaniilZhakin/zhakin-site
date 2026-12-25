# UN Comtrade live API validation — 2026-12-06

**Status:** READ-ONLY SOURCE CONTRACT VALIDATION  
**Repository baseline:** `main` at `52b52919c507d62823f0e0881b69ad9d97e894cb`  
**Validation target:** Australia, annual 2023, total exports, HS search classification  
**Publication status:** NOT APPROVED — candidate only

## Scope and method

On 2026-12-06, the three official UN Comtrade Public API endpoints already defined by the bounded dry-run collector were queried in read-only mode:

1. `/public/v1/preview/C/A/HS?reporterCode=36&period=2023&partnerCode=0&flowCode=X&cmdCode=TOTAL`
2. `/public/v1/getMetadata/C/A/HS?reporterCode=36&period=2023`
3. `/public/v1/getDa/C/A/HS?reportercode=36&period=2023`

All three requests returned successful responses. Each envelope had `count=1` and exactly one data row. No repository data, website content, or production observation was modified.

## Observed source response

| Field | Observed value |
|---|---:|
| Reporter | Australia (reporterCode 36) |
| Period | 2023 |
| Trade flow | Exports (`X`) |
| Partner | World (`0`) |
| Commodity | Total (`TOTAL`) |
| Search classification | HS |
| Actual classification | H6 |
| Preview primaryValue | 369,235,124,159.052 |
| Currency | AUD |
| Export valuation | FOB |
| Export partner interpretation | Last Known Destination |
| Export conversion factor | 0.664367483 |
| Aggregate record | `true` |
| Reported flag | `false` |
| Dataset code | `20036202301202100` |
| Availability totalRecords | 678,496 |
| Availability datasetChecksum | -1,405,316,983 |
| First release | 2024-02-07T18:11:49.53 |
| Last release | 2024-02-07T18:11:49.53 |
| Metadata publication date | 2024-02-07T19:06:37.0133333 |

## Contract checks

The live responses passed the following read-only checks:

- Three official API responses were received; no request returned an extraction error.
- Envelope counts matched the returned data arrays.
- Preview returned exactly one explicitly aggregated record.
- Reporter, period, partner, flow, commodity, type and frequency identities matched the requested query.
- Metadata and availability identified the same reporter-period dataset.
- Actual classification `H6` matched across preview, metadata and availability.
- The 17-digit `datasetCode` was preserved as an exact decimal string before JSON parsing; it must not be handled as an ordinary JavaScript number.
- Export-specific currency, conversion factor, valuation and partner interpretation were present and internally consistent.
- `totalRecords`, signed 32-bit `datasetChecksum`, and release timestamps passed structural checks.
- The preview's `isReported=false` provenance flag was retained explicitly.

**Result:** 12/12 independent response-contract checks passed.

## Interpretation and restrictions

This confirms that the current three-endpoint request pattern and the parser's key source-contract assumptions match a live UN Comtrade response for one bounded Australia 2023 aggregate candidate.

It does **not** establish that the preview value is a final, reported, or publication-ready national trade statistic. In particular, the API explicitly returned `isReported=false`. The value must remain a source preview candidate with its provenance flag visible; it must not be represented as a reported observation or promoted into the public analytical dataset on the basis of this check.

The dry-run collector remains bounded to three sequential public GET requests and returns an in-memory candidate only. This validation performed no writes, ingestion, commits to the production data directory, or publication.

## Next gates

1. Execute the repository's actual Node.js dry-run collector against these live endpoints in GitHub Actions or an equivalent controlled runtime.
2. Confirm its output preserves the exact dataset code and `isReported=false` flag.
3. Test at least one import query independently to verify import-specific metadata selection against a live response.
4. Record source limitations and reporting status before any proposal to ingest additional trade observations.
5. Keep production ingestion and publication disabled until all source, methodology, and governance gates are separately approved.

---
Prepared as an isolated engineering validation record. No production release or analytical-data publication is implied.


## Import-side live check

A separate read-only request set was run for the same reporter-period and commodity aggregate, with `flowCode=M` (imports). All three official endpoints returned one matching response. Nine additional contract checks passed:

- Preview flow identity was `M` and the record was explicitly aggregate.
- Reporter and period matched Australia 2023.
- The exact 17-digit dataset code matched across metadata and availability.
- Import-specific currency, conversion factor, valuation and partner interpretation were present.
- Import and export valuation/partner metadata were demonstrably different, confirming that direction-specific selection matters.
- Dataset vintage fields and the explicit `isReported` provenance flag were retained.

Observed import preview: `287861341163.506 AUD`; import conversion factor `0.664367483`; import valuation `CIF/FOB`; import partner interpretation `Origin`. The corresponding export metadata remains `FOB` / `Last Known Destination`. The preview again returned `isReported=false`.

**Combined live validation:** 21/21 response-contract checks passed across the export and import query cases. Both remain non-publishable source candidates; this is not approval for ingestion or public reporting.
