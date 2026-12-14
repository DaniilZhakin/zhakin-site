# ITG Protected Registers — Backend Architecture & Security Blueprint

**Document ID:** ITG-BE-001  
**Version:** 0.2 · 14 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT DEPLOYED  
**Related:** ITG-REG-001, ITG-REG-ALIGN-001, ITG-GEO-001, ITG-GEO-SVC-001

## 1. Decision boundary

The public site is a static presentation layer. Registers must not be implemented as browser-side storage, public JSON files, GitHub Pages content or an unauthenticated endpoint.

No backend provider is approved by this document. Cloudflare Worker/D1, a dedicated API/database or another managed provider must be evaluated specifically for ITG data residency, access control, encryption, auditability, backup/restore, cost, ownership and legal requirements. An infrastructure decision for another site subsystem does not automatically authorize ITG to reuse it.

The public information architecture and commercial register specification have been consolidated into the current main branch. This document defines a proposed protected-system architecture only. It does not create a live database or accept production records.

## 2. Target architecture

1. **Public website:** commodity categories, process explanation and a link to the official reception channel. No private records or credentials.
2. **Identity provider:** staff authentication, MFA, session lifecycle and account recovery.
3. **API gateway:** HTTPS, strict origin policy, request-size limits, rate limiting, CSRF protection where cookie sessions are used, schema validation and correlation IDs.
4. **Application API:** role- and deal-scoped authorization; business rules; state transitions; optimistic concurrency.
5. **Relational database:** normalized records for products, counterparties, sites, contacts, evidence metadata, requests, deals, versions, restrictions and approvals.
6. **Restricted evidence storage:** private object storage for contracts, identity/ownership documents and due-diligence evidence. Database stores opaque object references and metadata, not public URLs.
7. **Audit service:** append-only event history, immutable decision snapshots and privileged access logs.
8. **Compliance integrations:** separate provider adapters. Failure or absence produces HOLD, never PASS.

The public website remains functional if the API or identity provider is unavailable.

## 3. Data domains and ownership

| Domain | Master entity | Key relations | Visibility |
|---|---|---|---|
| Product catalogue | product | product_specification, product_evidence | Public taxonomy; detailed offers private |
| Counterparties | counterparty | sites, contacts, ownership_links, capabilities, evidence | Restricted |
| Requests | trade_request | request_documents, request_events, assigned_owner | Restricted; public intake is separate |
| Deals | deal | deal_version, parties, product_lines, route_nodes | Restricted |
| Controls | screening_event, deal_restriction, approval | deal_version, evidence, policy version | Restricted |
| Governance | user, role, permission, audit_event | all sensitive records | Strictly restricted |

A legal entity, a site, a contact, a product offer and a transaction are separate records. Similar company names are not sufficient grounds to merge entities. Canonical fields and status dimensions are defined in ITG-REG-ALIGN-001.

## 4. Authorization model

RBAC is mandatory, with object-level and deal-level scope checks. Roles below are proposed and require named owners before go-live.

- **ITG_ADMIN:** user/role administration and system configuration; no automatic right to approve own deals.
- **DEAL_OWNER:** create and manage assigned requests/deals; cannot self-approve restricted controls.
- **COUNTERPARTY_REVIEWER:** inspect and update identity/capability evidence.
- **COMPLIANCE_REVIEWER:** record scoped compliance findings and restrictions.
- **LEGAL_REVIEWER:** add legal review outcomes and conditions.
- **FINANCE_REVIEWER:** inspect payment and economics fields within assigned deals.
- **APPROVER:** approve only within delegated authority and only after required independent gates.
- **AUDITOR:** read-only access to permitted audit trails.
- **PUBLIC:** no authenticated register access.

Mandatory controls: MFA for all staff; least privilege; deny-by-default; short-lived sessions; immediate revocation; object-level authorization on every read, update, export and file download; separation of duties; no public self-registration into internal roles; no API secret, database credential or service token in browser code or repository.

## 5. Core lifecycle and transaction integrity

Request: RECEIVED → COMPLETENESS_REVIEW → IDENTITY_REVIEW → COMMERCIAL_REVIEW → TRANSACTION_SCREENING → QUALIFIED / ON_HOLD / DECLINED.

Counterparty: LEAD → CONTACTED → IDENTITY_REVIEW → CAPABILITY_REVIEW → COMPLIANCE_REVIEW → APPROVED_FOR_DEFINED_SCOPE, or ON_HOLD / REJECTED / ARCHIVED.

Deal: DRAFT → INTAKE → DUE_DILIGENCE → COMMERCIAL_REVIEW → LEGAL_REVIEW → APPROVAL_PENDING → APPROVED_FOR_EXECUTION → EXECUTION → CLOSED, with ON_HOLD / DECLINED / CANCELLED branches.

Each material change creates an immutable DealVersion and invalidates clearances tied to the prior version. Use optimistic concurrency (version or ETag / If-Match) to prevent silent overwrites. The canonical status crosswalk and deal-version binding rules are defined in ITG-REG-ALIGN-001.

## 6. Deal-scoped geography

The master geography dictionary is independent from deal controls. A restriction is stored against one immutable DealVersion with deal_id, deal_version_id, canonical geography ID/code, scope, reason and decision reference, creator/approver, effective period, policy version, evidence reference and audit event.

A deal-specific exclusion must never mutate the master country dictionary or propagate to another deal. Invalid or ambiguous restriction records produce HOLD. Mandatory sanctions, export controls and other applicable legal requirements are independently assessed for every transaction; a user-defined exclusion cannot waive legal obligations. This blueprint does not decide whether any real-world transaction is lawful.

## 7. Evidence and document security

- Store files only in private object storage with encryption at rest and in transit.
- Use opaque object IDs, short-lived signed download URLs and authorization checks at download time.
- Validate MIME type, file signature, size and malware scan result before release.
- Record issuer, document type, issue/expiry date, source, reviewer, verification status and hash.
- Never commit personal data, UBO files, passports, contracts, bank details or screening reports to Git.
- Apply retention, deletion, legal hold and data-subject request processes after legal review.
- Do not store payment card data or online banking credentials.

## 8. Audit and integrity

Every create/update/read of restricted evidence, status transition, export, permission change, approval and screening decision emits an append-only audit event with event_id, actor_id, actor_role, action, object_type, object_id, deal/version IDs, timestamp, correlation_id, request_id, minimal field-change summary, reason, approval reference and policy version.

Audit records must be tamper-evident and protected from ordinary administrator modification. Sensitive document contents and secrets must not be copied into audit payloads.

## 9. API boundary

The draft API contract is in openapi/itg-registers.openapi.yaml. All internal endpoints require authenticated staff identity and server-side authorization. Public website pages must not call internal endpoints directly without an approved public-intake design.

No endpoint may accept caller-supplied approved, verified, PASS, policy_status or allow_override values as authoritative decisions. State transitions and approvals are server-side commands with actor, scope and evidence.

## 10. Provider selection and go-live gates

Before implementation: approve data controller/operator, purpose, lawful basis, data residency and retention; select provider and confirm account ownership, incident response and exportability; threat-model API, identity provider, database, object storage and integrations; approve role matrix and segregation of duties; approve encryption/key management, backups, restore tests and audit retention; complete privacy, legal and security review.

Before pilot: isolated staging; migrations and rollback tested; MFA/RBAC and object-level authorization tested; negative authorization tests for every role and endpoint; audit tamper and restore tests; file upload malware/size/type tests; rate limiting, abuse and concurrency tests; synthetic end-to-end tests; independent security review; written go-live authorization.

## 11. Current implementation status

| Component | Status |
|---|---|
| Public ITG page and commercial register overview | Consolidated into main by PR #243; informational only |
| Public/internal register data specification | Documented; not a deployed database |
| Canonical register lifecycle contract | Working design in ITG-REG-ALIGN-001 |
| API contract | Draft only; placeholder endpoint |
| Database/provider | Not selected for ITG |
| Authentication/MFA/RBAC | Not implemented |
| Evidence storage | Not implemented |
| Audit service | Not implemented |
| Geography backend enforcement | Not implemented; reference design and tests are separate |
| Production records / live deals | None represented by this blueprint |

**No production data should be entered and no live trading decisions should rely on this blueprint.**
