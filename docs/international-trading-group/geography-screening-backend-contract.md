# Geography Screening Backend Contract

**Document:** ITG-GEO-BE-001  
**Version:** 0.1 · 12 December 2026  
**Status:** Architecture and API contract proposal — **BACKEND NOT IMPLEMENTED**  
**Repository scope:** INTERNATIONAL TRADING GROUP / Trade Control Center only.  
**Parent contract:** ITG-GEO-SVC-001.  
**Test basis:** ITG-GEO-TEST-001, GEO-001…GEO-026.

> This document defines a target server-side contract. It does not create an operational API, database, screening engine, legal opinion, sanctions determination, or transaction clearance.

## 1. Purpose and design boundary

Define the trusted boundary between the deal system, geography screening service, policy/evidence registries, and internal user interface. The browser is an untrusted presentation client. It may request a screening operation and read an authorized result; it may not supply or alter the authoritative deal snapshot, policy bundle, registry state, evidence status, or deal exclusions.

The service returns a **geography-gate decision only**. It does not replace party sanctions screening, export-control analysis, AML/KYC, product classification, end-use review, bankability, or jurisdiction-specific legal advice.

## 2. Required components and trust boundaries

| Component | Responsibility | Trust rule |
|---|---|---|
| API Gateway | Service authentication, request validation, rate limits, correlation | Reject unauthenticated callers before business processing |
| Authorization Policy Enforcement Point (PEP) | Verify actor, role, deal scope, operation scope | Authorization is checked server-side on every read and write |
| Deal Snapshot Adapter | Read an immutable authoritative DealVersion | Deal Service is the only authority for deal fields and deal_exclusions |
| Snapshot Canonicalizer | Canonical serialization and hash verification | A client-supplied hash is never accepted as proof |
| Geography Registry Adapter | Read versioned ISO/entity and alias registry | Unknown or conflicting references fail closed |
| Policy Bundle Resolver | Resolve approved, effective policy for the deal context | Caller cannot select or override a policy version |
| Screening Engine | Evaluate the complete set of required nodes | Deterministic decision for fixed snapshot + policy + registries + evidence |
| Decision Store | Persist immutable screening and clearance records | No in-place mutation of a decision |
| Idempotency Store / Queue | Deduplicate requests and process asynchronous work | Same key + same canonical payload returns same resource |
| Append-only Audit Store | Record actor, inputs, decision references and administrative events | Tampering must be detectable; secrets and raw sensitive documents excluded |

### 2.1 Authoritative snapshot source

The Deal Snapshot Adapter MUST retrieve the requested `deal_id` and `deal_version_id` from the authoritative Deal Service using a service identity with read-only, least-privilege access.

The adapter MUST verify:
- the returned `deal_id` equals the path `deal_id`;
- the returned `deal_version_id` equals the path `deal_version_id`;
- the version is immutable and exists;
- the canonical snapshot hash is calculated server-side;
- `deal_exclusions[]` belongs to that exact immutable version;
- required fields and provenance are present.

A mismatch, missing version, mutable draft, unavailable source, or invalid snapshot produces no PASS. Where a durable decision can be recorded, return HOLD with a reason code; otherwise return a transport/service error and keep the gate non-cleared.

### 2.2 Deal-scoped exclusion invariant

An exclusion is authoritative only when it is present in the Deal Service record for the exact immutable version being screened. The browser cannot add, remove, or modify it.

An exclusion matching a node causes FAIL for that deal version only. It MUST NOT mutate the master geography registry, global market policy, another deal, or another deal version. IR / IRN / 364 and approved aliases remain resolvable to canonical IR in the shared registry. If IR is not excluded in the current deal version, apply that deal's ordinary market policy and all independent legal/compliance checks.

An unknown or ambiguous exclusion reference is not ignored; it produces HOLD.

## 3. Identity, authentication and authorization

### 3.1 Authentication

- Human users authenticate through the organization's approved identity provider; the gateway receives a verifiable user identity and session context.
- Service-to-service calls use short-lived, audience-restricted credentials (for example, workload identity or mTLS-bound tokens).
- Tokens must not be placed in browser storage, query strings, logs, or audit payloads.
- Authentication failure returns 401. Expired, invalid-audience, or invalid-signature credentials are rejected.

### 3.2 Authorization

Authorization is evaluated on every operation using the tuple:

`(actor_id, actor_type, role, action, deal_id, deal_version_id, resource_id)`.

Minimum proposed permissions:

| Role | Start screening | Read result | Validate clearance | Administer policy |
|---|---:|---:|---:|---:|
| Deal Owner | Yes, assigned deals only | Assigned deals | Assigned deals | No |
| Compliance Reviewer | Yes, authorized scope | Authorized scope | Authorized scope | No |
| Compliance Approver | Yes, authorized scope | Authorized scope | Authorized scope | No |
| System Service | Explicit service scope only | Explicit service scope only | Explicit service scope only | No |
| Policy Administrator | No by default | Audit/policy scope | No by default | Controlled policy workflow |
| Auditor | No | Read-only assigned audit scope | No | No |

This is a proposed minimum matrix, not an approved organizational delegation. Role assignment, separation of duties, escalation, and approval authority require formal business/compliance sign-off before implementation.

A user with access to one deal must not gain access to another deal by changing a path parameter or resource identifier. Unauthorized access returns 403 (or 404 where the approved anti-enumeration policy requires resource concealment).

## 4. API surface

All endpoints are internal, versioned, TLS-only, and unavailable to unauthenticated public clients.

### 4.1 Start a screening

`POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/geography-screenings`

Headers:
- `Authorization: Bearer <short-lived token>`
- `Idempotency-Key: <opaque unique key>`
- `X-Correlation-ID: <trace identifier>`
- `Content-Type: application/json`

Request body (allowlisted fields only):

```json
{
  "requested_by": "user-or-service-subject",
  "reason": "initial-review",
  "force_refresh": false
}
```

The server MUST reject unknown fields, including but not limited to `snapshot`, `nodes`, `deal_exclusions`, `country_status`, `policy_version`, `allow_override`, `force_pass`, and caller-supplied evidence status. The `requested_by` value is informational only and MUST match or be derived from the authenticated principal; it cannot impersonate another actor.

Processing sequence:
1. Authenticate and authorize the actor for the exact deal and version.
2. Validate path identifiers and allowlisted request schema.
3. Canonicalize the request for idempotency comparison.
4. Claim the idempotency key in the caller/deal scope.
5. Load and verify the authoritative immutable DealVersion.
6. Resolve active policy and registry/evidence versions server-side.
7. Persist a QUEUED screening resource and audit event atomically with an outbox/queue record.
8. Return 202 Accepted.

Accepted response:

```json
{
  "screening_id": "scr_test_opaque",
  "deal_id": "deal_test_opaque",
  "deal_version_id": "version_test_opaque",
  "status": "QUEUED",
  "created_at": "2026-12-12T00:00:00Z",
  "correlation_id": "corr_test_opaque"
}
```

No real identifiers or timestamps are prescribed by this example.

### 4.2 Read a screening result

`GET /internal/v1/geography-screenings/{screening_id}`

The server re-authorizes access against the screening's bound `deal_id` on every request. A screening ID is not a bearer capability.

Response fields:
- `screening_id`, `deal_id`, `deal_version_id`, `deal_version_no`;
- `snapshot_hash`, `policy_version`, `iso_reference_version`, `alias_registry_version`, `evidence_set_hash`;
- `status`: QUEUED | RUNNING | PASS | HOLD | FAIL | ERROR;
- `reason_codes[]`, `evaluated_nodes[]` with minimum necessary references;
- `evaluated_at`, `valid_until`, `review_required`;
- `audit_event_id`, `decision_hash`.

Do not return raw KYC/UBO files, full bank account details, personal documents, tokens, or unrestricted source payloads. Evidence references must be separately authorized.

### 4.3 Validate clearance applicability

`POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/geography-clearance/validate`

Request body:

```json
{
  "screening_id": "scr_test_opaque"
}
```

The caller cannot submit a decision status, snapshot hash, policy version, or a replacement deal identifier in the body.

The server MUST:
1. authorize the actor for the path deal/version;
2. load the screening record by ID;
3. require exact equality of `deal_id`, `deal_version_id`, and `snapshot_hash` binding;
4. load the current authoritative DealVersion and recalculate/verify its canonical hash;
5. verify the policy, ISO registry, alias registry, and evidence versions remain applicable and unexpired;
6. require the stored result status to be PASS;
7. verify `valid_until` has not elapsed and no revocation/re-screen event supersedes the decision.

Response:

```json
{
  "valid": false,
  "status": "HOLD",
  "reason_codes": ["CLEARANCE_BINDING_MISMATCH"],
  "screening_id": "scr_test_opaque",
  "deal_id": "deal_test_opaque",
  "deal_version_id": "version_test_opaque",
  "validated_at": "2026-12-12T00:00:00Z"
}
```

A valid response may return `valid: true` only when every binding and freshness check passes and the original decision is PASS. Validation does not itself grant legal permission to transact.

## 5. Clearance binding and decision identity

Every screening decision MUST be bound to all of the following:
- `deal_id`;
- `deal_version_id` and `deal_version_no`;
- server-calculated `snapshot_hash`;
- `policy_version` and policy bundle hash;
- `iso_reference_version`;
- `alias_registry_version`;
- `evidence_set_hash` (or explicit versioned evidence references);
- screening engine version;
- `evaluated_at` and `valid_until`.

The decision hash is calculated over a canonical, deterministic representation of the binding fields, status, reason codes, and evidence references. A decision for another deal is invalid even if version ID and snapshot hash happen to match. This explicitly enforces GEO-026.

## 6. Status and fail-closed semantics

| Condition | Decision / API behavior |
|---|---|
| Confirmed BLOCKED node or current deal-version exclusion match | FAIL |
| Unknown/ambiguous geography or exclusion reference | HOLD |
| Missing mandatory route node or incomplete snapshot | HOLD |
| Policy/registry/evidence unavailable or stale | HOLD |
| Snapshot mismatch, stale version, or invalid binding | HOLD / clearance valid=false |
| Confirmed FAIL already established before a dependency fault | Preserve FAIL and record the fault |
| Every required node approved, evidence fresh, complete route, exact binding | PASS for this geography gate only |
| Unexpected processing failure | ERROR resource where safely persisted; gate remains non-cleared |

Priority is FAIL > HOLD > PASS. ERROR is an operational processing state, never an approval state. A timeout, 5xx response, missing result, or client-side cache must never be interpreted as PASS.

## 7. Idempotency, concurrency and replay

- Idempotency keys are scoped by authenticated principal/service, operation, and deal/version.
- Store a hash of the canonical allowlisted request payload, not secrets.
- Same key + same payload returns the original resource and does not enqueue a second effective screening.
- Same key + different payload returns 409 IDEMPOTENCY_CONFLICT.
- Concurrent submissions must be serialized by a unique constraint or equivalent atomic claim.
- A screening worker must re-check that the authoritative DealVersion and policy/evidence references are still current before finalizing PASS.
- If the deal changes during processing, the result is bound only to the originally fetched immutable version; it cannot clear a newer version.
- Duplicate event delivery is idempotent. Use an outbox/inbox pattern or equivalent durable deduplication.
- Replays of old clearance IDs cannot restore revoked or expired clearance.

## 8. Persistence and audit model

Minimum logical records:

1. **ScreeningRequest** — request ID, principal, deal/version, idempotency hash, correlation ID, created time.
2. **ScreeningDecision** — immutable status, reasons, binding tuple, engine version, decision hash, validity.
3. **EvidenceReference** — source ID, source version, observed time, expiry, reviewer reference, content hash; avoid raw sensitive documents in the screening database.
4. **PolicyBundleReference** — immutable policy ID/version/hash, approval metadata and effective interval.
5. **AuditEvent** — actor/service principal, action, resource, timestamp, correlation, previous event hash, event hash.
6. **OutboxEvent** — durable event publication record and delivery state.

Decision and audit records are append-only. Corrections create a superseding event/decision; they do not rewrite history. Retention, deletion exceptions, legal holds, residency, encryption, key management, and auditor access require approved data-governance policies.

## 9. Re-screening and revocation triggers

Create a new screening whenever:
- a new DealVersion is created or any material deal field changes;
- deal exclusions change;
- policy bundle, ISO registry, alias registry, or evidence status changes;
- a source is revoked, expires, or is corrected;
- a route, party, bank, carrier, insurer, agent, end user, goods origin, or end-use field changes;
- a screening expires or a material discrepancy is detected.

A superseding event marks prior clearance as no longer current for operational use. The historical decision remains auditable. Until a new valid PASS is produced, the gate is HOLD/non-cleared. A later PASS must never erase a prior FAIL event.

## 10. Error contract

| HTTP | Code | Required behavior |
|---:|---|---|
| 400 | INVALID_REQUEST | Reject malformed identifiers/body; no decision approval |
| 401 | AUTHENTICATION_REQUIRED | Reject request |
| 403 | DEAL_SCOPE_FORBIDDEN | Reject request and audit security event |
| 404 | RESOURCE_NOT_FOUND | No resource details leaked |
| 409 | IDEMPOTENCY_CONFLICT / VERSION_CONFLICT | No duplicate decision; return conflict |
| 422 | SNAPSHOT_INVALID | Persist HOLD if safely possible; otherwise return error with non-cleared gate |
| 429 | RATE_LIMITED | Retry guidance; no clearance |
| 503 | DEPENDENCY_UNAVAILABLE | HOLD/non-cleared; retry safely |
| 500 | INTERNAL_ERROR | ERROR/non-cleared; audit correlation reference |

Clients must use explicit status fields, not infer approval from HTTP 2xx alone. A 202 means only that work was accepted.

## 11. Contract and security test requirements

Add backend contract/integration tests when a backend exists. Until then, these are requirements only; synthetic reference tests do not prove implementation.

| Test ID | Required assertion |
|---|---|
| BE-001 | Browser-supplied snapshot or nodes are rejected; adapter snapshot is authoritative |
| BE-002 | Browser cannot add/remove deal_exclusions or change policy/registry versions |
| BE-003 | Authenticated user cannot read or screen an unassigned deal |
| BE-004 | Screening path deal/version must exactly match Deal Service response |
| BE-005 | Same version ID/hash on a different deal cannot reuse clearance (GEO-026) |
| BE-006 | Same idempotency key and payload returns the same screening resource |
| BE-007 | Same idempotency key with a different payload returns 409 |
| BE-008 | Concurrent identical requests create one effective screening |
| BE-009 | Deal changes during worker processing cannot clear the new version |
| BE-010 | Stale policy, registry, alias, or evidence invalidates clearance |
| BE-011 | Dependency timeout never returns PASS |
| BE-012 | Confirmed FAIL survives a later dependency failure |
| BE-013 | Replayed or revoked clearance cannot be reactivated |
| BE-014 | Audit tampering is detected; decision history remains append-only |
| BE-015 | Responses do not disclose raw KYC/UBO, bank data, secrets, or unrelated deal data |
| BE-016 | HTTP 202/5xx/timeout and missing resources are never interpreted as PASS |
| BE-017 | Role separation prevents a single unapproved actor from changing policy and approving a deal |
| BE-018 | Duplicate outbox/event delivery is idempotent and does not create conflicting active clearances |

Required test layers: schema/contract, unit, integration with stubbed authoritative dependencies, concurrency/replay, fault injection, authorization, security, audit integrity, and privacy review. All fixtures must be synthetic.

## 12. Legal, compliance and governance separation

The geography service must not become the source of legal truth. Sanctions lists, export-control rules, restricted-party lists, ownership/control analysis, sectoral restrictions, licensing requirements, and bank policies require separate authoritative sources, jurisdiction-specific interpretation, effective dates, reviewer accountability, and legal/compliance approval.

No geography PASS may override a legal/compliance HOLD or FAIL. Overall deal authorization is an orchestration of independent gates and requires separately defined decision rights and human approvals. The proposed role matrix and API contract remain subject to approval by the business owner, security, privacy, legal, and compliance functions.

## 13. Implementation gates

Before backend implementation:
1. Approve Deal Service ownership, immutable version semantics, snapshot schema, and hash algorithm.
2. Approve the identity provider, service identity model, role mapping, and deal-level authorization policy.
3. Approve the geography registry, alias registry, policy bundle lifecycle, and evidence-source governance.
4. Approve data classification, retention, residency, encryption, audit immutability, and incident response.
5. Approve decision rights, separation of duties, human review, and legal/compliance boundaries.

Before production:
- implement the adapters, API, worker, stores, event handling, and monitoring;
- pass BE-001…BE-018 and GEO-001…GEO-026 at the appropriate test levels;
- complete threat modeling, independent security/privacy/legal review, operational resilience and recovery testing;
- obtain written business, security, and compliance sign-off.

**Current implementation status: BACKEND NOT IMPLEMENTED.** This contract is a design artifact only. No endpoint, database, adapter, authentication/authorization flow, queue, or operational screening capability is claimed to exist.

## 14. Machine-readable contract package

The following artifacts are maintained alongside this design contract:

| Artifact | Path | Purpose |
|---|---|---|
| OpenAPI 3.1 | `openapi/geography-screening.openapi.yaml` | Internal API paths, operations, headers, request/response schemas, status codes and security scheme |
| Deal Snapshot JSON Schema | `schemas/deal-snapshot.schema.json` | Immutable authoritative DealVersion shape, including deal-version-scoped exclusions |
| Clearance Binding JSON Schema | `schemas/clearance-binding.schema.json` | Immutable decision identity and freshness/version binding |
| Synthetic contract fixtures | `fixtures/geography-screening-contract-fixtures.json` | Positive, negative, replay, fail-closed and deal-scope examples |

The OpenAPI server URL and schema identifiers use reserved placeholder domains and are not deployed service addresses. Replace them only after environment ownership, DNS, TLS, gateway and service discovery have been formally approved.

The JSON files are parsed and checked by `tests/test_geography_screening_contract_artifacts.py`. Those checks validate artifact structure and selected invariants; they are **not** a full JSON Schema validator, OpenAPI conformance validator, API test, or backend integration test. Before implementation, add standards-compliant OpenAPI/JSON Schema linting and runtime contract tests to the build.

### Fixture interpretation

- FIX-001 demonstrates a deal-version-local exclusion and an expected FAIL for that deal version only.
- FIX-002 deliberately does not prescribe PASS: Iran resolves to canonical IR in the shared registry, then the deal's ordinary market policy and independent legal/compliance gates must be evaluated.
- FIX-003 demonstrates fail-closed HOLD for an unresolved exclusion reference.
- FIX-004 rejects client attempts to inject deal exclusions or policy versions.
- FIX-005 proves that coincidentally equal version identifiers and hashes cannot make a clearance portable across deals.
- FIX-006 and FIX-007 cover dependency failure and idempotency conflict.

All identifiers, hashes, timestamps and examples are synthetic. They are not live counterparties, transactions, legal findings, or screening evidence.

**Implementation boundary remains unchanged: BACKEND NOT IMPLEMENTED.**
