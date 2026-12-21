# ITG Deal API & Report Package Contract

**Document ID:** ITG-DEAL-API-001  
**Version:** 0.1 · 21 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT IMPLEMENTED  
**Scope:** INTERNATIONAL TRADING GROUP / International Trade Control Center.

> This contract is a design artifact only. It does not create a live API, database, identity provider, evidence vault, report-issuance authority or operational trading workflow. Examples use synthetic identifiers only.

## 1. Purpose and boundaries

Define the server-side hand-off between Trade Request, Deal, immutable DealVersion, Evidence Register, gate decisions and the two-document analytical package.

The public page at `/international-trading-group.html` remains an informational presentation layer. It must not read or write protected records, expose internal endpoints, store deal data in browser storage, or publish private records as JSON or static files.

Canonical domain rules remain governed by:
- `deal-intake-template.md` — request intake and Request/Deal distinction;
- `deal-intake-report-integration-map.md` — lifecycle and report traceability;
- `control-center-data-model.md` and `register-lifecycle-alignment.md` — record identity, lifecycle and versioning;
- `protected-registers-backend-architecture.md` — security and protected-system boundaries;
- `geography-screening-backend-contract.md` — deal-version-bound geography decisions;
- `pdf-analytical-report-standard.md` — report content, evidence labels and limitations.

This document adds an API hand-off contract; it does not override those domain documents.

## 2. Canonical resources

| Resource | Identity | Rule |
|---|---|---|
| Trade Request | `request_id` | Intake record; not a deal, order or commitment |
| Deal | `deal_id` | Container created only after qualified conversion |
| Deal Version | `deal_version_id`, `version_no` | Immutable snapshot of material terms |
| Evidence Item | `evidence_id` | Immutable evidence identity with appended review events |
| Gate Decision | `decision_id` | Immutable result for one gate and exact DealVersion |
| Approval | `approval_id` | Authorized decision scoped to exact DealVersion, conditions and expiry |
| Report Package | `package_id` | One analytical report and one separate ZHAKIN TEAM conclusion |

All IDs are opaque server-generated identifiers. Client-provided identifiers may be accepted only as references to existing resources after authorization; they never establish ownership or authority.

## 3. API conventions

- Internal API prefix: `/internal/v1`; TLS only.
- All operations require authenticated staff or an explicitly scoped service principal.
- Authorization tuple: `(actor, role, action, deal_id, deal_version_id, resource_id)`.
- Deny by default; check object-level and deal-level access on every read, write, export and file operation.
- Mutations require `Idempotency-Key`; writes to versioned resources use `If-Match` / ETag or an equivalent expected-version token.
- Responses include `request_id` (trace/correlation identifier) and server timestamps.
- Unknown request properties are rejected (`additionalProperties: false` at contract boundaries).
- Errors use stable machine-readable `code`, safe `message`, and `correlation_id`; never return stack traces, secrets or protected source payloads.
- No public unauthenticated endpoint is defined here. Public enquiries continue through the separately governed official reception process.

## 4. Proposed endpoint surface

| Method and path | Purpose | Success |
|---|---|---|
| `POST /internal/v1/trade-requests` | Register staff-entered intake | `201 RECEIVED` |
| `GET /internal/v1/trade-requests/{request_id}` | Read authorized request | `200` |
| `POST /internal/v1/trade-requests/{request_id}/qualification` | Record qualification decision | `201` |
| `POST /internal/v1/trade-requests/{request_id}/convert-to-deal` | Convert a qualified request | `201` |
| `GET /internal/v1/deals/{deal_id}` | Read authorized deal summary | `200` |
| `POST /internal/v1/deals/{deal_id}/versions` | Create immutable DealVersion | `201` |
| `GET /internal/v1/deals/{deal_id}/versions/{deal_version_id}` | Read exact snapshot and binding metadata | `200` |
| `POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/evidence-references` | Attach protected evidence reference | `201` |
| `POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/gate-decisions` | Record a scoped human/service gate result | `201` |
| `POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/report-packages` | Create a draft package request | `202` |
| `GET /internal/v1/report-packages/{package_id}` | Read package status and artifact metadata | `200` |
| `POST /internal/v1/report-packages/{package_id}/validate` | Validate binding and QA readiness | `200` |

This is a proposed surface, not an approved production route map. Endpoint implementation requires provider, identity, data-residency, privacy, security and governance decisions.

## 5. Request-to-deal conversion

Conversion is allowed only when the request is in a formally qualified state and an authorized actor records the conversion decision.

The server must:
1. load the authoritative request and its append-only event history;
2. verify the actor's role and assignment;
3. verify required intake fields and documented qualification outcome;
4. create a new `deal_id` (never reuse `request_id`);
5. create DealVersion 1 from a server-validated canonical snapshot;
6. bind the new deal to the source request;
7. record conversion event and audit event atomically.

A missing field, unresolved identity/authority concern, incomplete commercial scope or unresolved mandatory control prevents conversion or results in HOLD. A filled field, uploaded file or elapsed time is not a qualification decision.

## 6. Immutable DealVersion and snapshot binding

A DealVersion is immutable after creation. A material change creates a new version and preserves the prior snapshot and decisions.

Minimum binding fields:
- `deal_id`, `deal_version_id`, `version_no`;
- canonical snapshot and server-calculated `snapshot_hash`;
- `created_at`, `created_by`, `change_reason`;
- schema/model version;
- source request reference;
- version state and supersession relationship.

The server calculates the hash from a documented canonical serialization. A caller-supplied hash is never accepted as proof. Every gate decision, clearance, approval and report package must reference the exact `deal_id`, `deal_version_id` and `snapshot_hash`.

Changes to parties, ownership/control, representatives, product/specification, origin, quantity, price/currency, delivery terms, destination, end user/end use, route/transit, banks, payer/payee, carrier, insurer or contractual role require a new version and reassessment of affected controls.

Prior decisions remain in history but are not automatically reusable for a new version. Geography restrictions remain deal- and version-scoped; they must not mutate the shared geography dictionary or become global country exclusions.

## 7. Evidence and gate decision hand-off

An evidence reference contains only metadata and an opaque protected-storage reference. The API must not expose unrestricted object URLs or accept a browser-supplied `verified=true` assertion.

Minimum evidence metadata:
- `evidence_id`, evidence type, subject and scope;
- source/issuer, acquisition method and observed/received dates;
- validity dates where applicable;
- access classification;
- content hash where supported by approved storage;
- review status, reviewer, review time and verification scope;
- supersession relationship.

Canonical evidence statuses: `RECEIVED`, `PENDING_REVIEW`, `VERIFIED`, `REJECTED`, `EXPIRED`, `SUPERSEDED`.

Gate statuses: `NOT_STARTED`, `IN_PROGRESS`, `PASS`, `HOLD`, `FAIL`, `EXPIRED`. A gate decision is immutable and includes gate code, exact version binding, reviewer/service identity, policy version, evidence references, reason codes, decision time and validity period.

The API must reject client-supplied authoritative fields such as `PASS`, `verified`, `approved`, `policy_status`, `snapshot_hash`, `decision_hash` or `allow_override`. Human review outcomes are recorded through an authorized command with explicit actor, scope, evidence and reason. Automation failure or unavailable data yields HOLD/NOT ASSESSED, never PASS.

## 8. Report package contract

A package is bound to one exact DealVersion and one evidence cut-off. It contains exactly two distinct artifacts:
1. `ANALYTICAL_REPORT`;
2. `ZHAKIN_TEAM_CONCLUSION`.

The package manifest must include:
- `package_id`, `deal_id`, `deal_version_id`, `version_no`;
- `snapshot_hash`, `evidence_set_hash`, `evidence_cutoff_at`;
- report-standard version and separate template versions;
- exactly one artifact of each required type;
- artifact IDs, media type, page count, byte size and SHA-256 after rendering;
- generator/version metadata, QA status and timestamps.

The two documents must share the same deal/version/evidence binding but remain separate files and separate artifact identities. A conclusion cannot silently replace or be embedded as the analytical report.

Package lifecycle proposal:
`REQUESTED → GENERATING → DRAFT → READY_FOR_REVIEW → RELEASED`, with `FAILED`, `ON_HOLD` and `SUPERSEDED` branches.

Only DRAFT/READY_FOR_REVIEW packages may be rendered in a prototype generator. RELEASED requires a separate authorized release action and governance approval. Rendering is not approval, legal clearance or permission to transact.

## 9. Fail-closed validation

Before a package can reach READY_FOR_REVIEW, validate:
- exact DealVersion and canonical snapshot hash;
- evidence-set membership, evidence cut-off and evidence freshness;
- unique package, artifact and evidence IDs;
- exact two-artifact cardinality and required artifact types;
- approved report standard and pinned template versions;
- no expired or superseded mandatory evidence silently treated as current;
- required gate decisions and open items represented without converting HOLD/FAIL into PASS;
- source/assumption/limitation traceability;
- artifact hashes, PDF readability, page dimensions and content-to-manifest binding;
- no output overwrite and no partial package left after failure.

A critical FAIL cannot be compensated by a score or by positive economics. Missing mandatory inputs produce HOLD or NOT ASSESSED. The package must not be released if any binding or integrity check fails.

## 10. Security and audit requirements

- MFA, RBAC, object-level authorization and separation of duties.
- No public self-registration for internal roles.
- Private encrypted evidence storage; opaque references and short-lived authorized downloads.
- Upload controls: file signature/MIME/size validation, malware scanning and quarantine.
- Append-only, tamper-evident audit events for reads of restricted evidence, writes, exports, transitions, approvals and permission changes.
- No secrets, tokens, bank credentials or raw sensitive document contents in logs.
- Rate limits, request-size limits, schema validation, correlation IDs and abuse monitoring.
- Backup/restore tests, retention and deletion rules, incident response and independent security review before pilot.
- Production, staging and development remain separate.

## 11. Error semantics

| HTTP | Meaning | Required handling |
|---|---|---|
| 400 | Invalid schema or unsupported field | Reject; no state change |
| 401 | Missing/invalid authentication | Reject before domain processing |
| 403 | Authenticated actor lacks scope | Deny and audit safely |
| 404 | Resource absent or concealed by anti-enumeration policy | No data disclosure |
| 409 | Version/ETag conflict or idempotency-key payload mismatch | Reload and reconcile; never overwrite silently |
| 422 | Domain invariant or lifecycle precondition failed | Return stable reason code; no transition |
| 429 | Rate limit exceeded | Retry only under documented policy |
| 503 | Authoritative dependency unavailable | Keep gate non-cleared; no PASS |

## 12. Acceptance criteria for a future synthetic prototype

- Request ID and Deal ID are distinct; conversion creates a linked Deal and version 1.
- Material change creates version 2; version 1 remains unchanged.
- Every decision and package is bound to exact deal/version/snapshot.
- Cross-deal and cross-version identifier substitution is denied.
- Caller-supplied approval, verification, PASS and hash fields are rejected.
- Idempotent retry returns the same resource; changed payload under the same key returns conflict.
- Stale ETag/version writes return conflict without mutation.
- A geography exclusion applies only to its exact deal version.
- A report package cannot be READY_FOR_REVIEW without exactly one report and one separate conclusion.
- Any missing mandatory evidence, stale binding or failed integrity check prevents release.
- Audit events are emitted for all protected reads and mutations.
- All tests use synthetic data; no live deal records or restricted documents are introduced.

## 13. Open governance decisions

Before implementation, formally decide:
1. legal operator, controller/processor roles and operating jurisdiction;
2. data residency, lawful basis, retention and deletion;
3. identity provider, MFA, named role owners and delegated approval authority;
4. hosting/database/object-storage provider and account ownership;
5. encryption/key management, audit retention, backup and incident response;
6. report standard/template ownership and release authority;
7. independent legal, privacy and security review.

Until these decisions are approved, this remains a working design. No production API, database, evidence vault, automated clearance or live deal processing is authorized by this document.
