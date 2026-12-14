# ITG Register & Lifecycle Alignment — Canonical Data Contract

**Document ID:** ITG-REG-ALIGN-001  
**Version:** 0.1 · 14 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT OPERATIONAL  
**Scope:** Reconciliation of ITG-REG-001, ITG-BE-001, the draft OpenAPI contract, ITG-OPS-HANDBOOK-001 and the Trade Control Center workflow.  
**Dependency:** Stacked on the protected-register foundation branch; no runtime implementation is included.

## 1. Purpose and decision boundary

The current ITG design package contains overlapping but non-identical field names and status vocabularies for products, counterparties and trade requests. This document establishes a proposed canonical contract so that the public information architecture, internal operating model, API and future dashboard do not evolve as separate incompatible systems.

This is a design crosswalk, not an approval of business policy or a deployed schema. It does not authorize collection of live personal, banking, ownership or counterparty data. No backend, database, authentication, evidence storage or production endpoint is created.

## 2. Canonical design rules

1. **Separate lifecycle from evidence.** A record's workflow status, evidence quality and publication eligibility are different dimensions. Never compress them into one generic VERIFIED flag.
2. **Separate entity from transaction.** A legal entity, site, person, product, offer, request, deal and immutable deal version are distinct records.
3. **Scope approvals.** A counterparty approval must identify the deal, role, product/scope, reviewer, evidence, date and expiry. It is not a universal endorsement.
4. **Preserve provenance.** Every material value carries source, observed/received date, reviewer and confidence/verification state where relevant.
5. **Unknown is explicit.** Missing information is UNKNOWN / NOT_PROVIDED, not zero, false, inferred or silently defaulted.
6. **Fail closed.** Missing mandatory evidence, ambiguous restriction data, failed integrations or stale clearance cannot produce PASS.
7. **Keep geography reference data complete.** Deal restrictions attach to a deal version; they do not mutate the master country dictionary or propagate to unrelated deals.
8. **No public sensitive data.** Private records, contact details, UBO information, quotations, bank data and screening outcomes remain in a protected system.

## 3. Canonical Product Register contract

### 3.1 Record dimensions

Use separate fields:

- `record_status`: DRAFT, UNDER_REVIEW, ACTIVE, SUSPENDED, ARCHIVED.
- `evidence_status`: NOT_PROVIDED, PENDING, PARTIALLY_VERIFIED, VERIFIED, EXPIRED, REJECTED.
- `publication_status`: INTERNAL_ONLY, PUBLIC_SUMMARY_PENDING, PUBLIC_SUMMARY_APPROVED, NOT_PUBLISHABLE.

The status dimensions are independent. For example, an ACTIVE internal product record may have evidence_status=PENDING and publication_status=INTERNAL_ONLY. This does not make the product offerable or available.

### 3.2 Required canonical fields

- `product_id` — stable immutable identifier.
- `category_code` — controlled taxonomy.
- `product_name` and optional `product_variant`.
- `specification_version` and structured measurable attributes.
- `unit_of_measure`; quantity fields always include unit and tolerance.
- `hs_code` plus `hs_code_status` (PROVISIONAL / VERIFIED / NOT_PROVIDED); never infer classification silently.
- `origin_country` plus origin evidence reference and verification state when known.
- `production_period` / harvest year where applicable.
- `packaging`, `storage_requirements`, applicable standards and regulatory requirements.
- `record_status`, `evidence_status`, `publication_status`.
- `record_owner`, `created_at`, `updated_at`, `verified_at`, `verified_by` as applicable.
- Evidence references are IDs to protected evidence metadata, never public file URLs.

A category-only catalogue entry is not an offer. Availability, quantity, price, origin, supplier authority and shipment window are deal- or offer-specific and require current evidence.

## 4. Canonical Counterparty Register contract

### 4.1 Record dimensions

- `onboarding_status`: LEAD, CONTACTED, IDENTITY_REVIEW, CAPABILITY_REVIEW, COMPLIANCE_REVIEW, APPROVED_FOR_DEFINED_SCOPE, ON_HOLD, REJECTED, DORMANT, ARCHIVED.
- `identity_evidence_status`: NOT_PROVIDED, PENDING, VERIFIED, EXPIRED, REJECTED.
- `capability_evidence_status`: NOT_PROVIDED, PENDING, VERIFIED, EXPIRED, REJECTED.
- `compliance_review_status`: NOT_STARTED, IN_REVIEW, HOLD, CLEARED_FOR_DEFINED_SCOPE, REJECTED, EXPIRED.

These dimensions must not be collapsed into one trust score. CLEARED_FOR_DEFINED_SCOPE is a dated review outcome, not a guarantee or blanket approval.

### 4.2 Entity boundaries and core fields

Maintain separate entities for:
- `counterparty` — legal entity master;
- `counterparty_site` — registered, production, storage, office or loading location;
- `counterparty_contact` — professional contact and authority evidence;
- `ownership_link` — parent/beneficial ownership relationship, subject to lawful collection;
- `counterparty_capability` — evidenced role, product, capacity, site and period;
- `evidence_item` — issuer, type, dates, source, hash and verification;
- `screening_event` — scope, source, timestamp, reviewer, policy version and result;
- `counterparty_deal_approval` — deal/version-specific role and approval record.

Minimum master fields: `counterparty_id`, legal name, jurisdiction of registration, registration number where available, legal form where known, official website/source, record owner and timestamps. Registered address, contacts, ownership and documents are protected fields.

A counterparty approval must be bound to `deal_id`, `deal_version_id`, approved role, product/scope, evidence set, decision owner, decision timestamp and review/expiry date. Material changes invalidate the affected review.

## 5. Canonical Trade Request Register contract

### 5.1 Canonical lifecycle

`RECEIVED → COMPLETENESS_REVIEW → IDENTITY_REVIEW → COMMERCIAL_REVIEW → TRANSACTION_SCREENING → QUALIFIED`

Alternative outcomes at applicable gates: `INCOMPLETE`, `ON_HOLD`, `DECLINED`, `CLOSED`, or `CONVERTED_TO_DEAL`.

A request is not a deal, order, contract, confirmed buyer demand or confirmed seller offer. Conversion creates a separate Deal record and preserves the source request and its history.

### 5.2 Required fields

- `request_id`, `received_at`, `source_channel`, `request_direction` (BUY_REQUEST / SELL_OFFER).
- Submitting legal entity, jurisdiction, professional contact reference and authority status.
- Requested product, specification/version and acceptable tolerances.
- Quantity, unit, tolerance and frequency; missing values are explicitly UNKNOWN.
- Delivery window, origin, destination and known transit nodes.
- `incoterms_edition`, rule and named place before comparable pricing.
- Packaging, inspection, documentary and regulatory requirements as applicable.
- Target price/currency/validity only when supplied, with source and timestamp.
- Intended end use/end user where applicable, collected through an approved protected workflow.
- Evidence references, assigned owner, next action, due date and status history.
- `linked_deal_id` only after qualified conversion.

No passport, personal banking data, UBO files or confidential contracts are accepted through the public website or an unapproved public form.

## 6. Deal and immutable version contract

A Deal is the commercial case container. Each material change to parties, ownership, product, specification, quantity, price basis, currency, origin, destination, transit, bank, carrier, insurer, end user, end use or contractual role creates a new immutable `deal_version`.

Minimum identifiers and controls:
- `deal_id`, `deal_version_id`, monotonically increasing version number;
- canonical snapshot and cryptographic snapshot hash;
- `change_reason`, actor, timestamp and source references;
- policy version and review state;
- prior-version relationship;
- clearance references bound to the exact deal ID, version ID, snapshot hash and policy version.

A clearance for one version cannot be reused for another deal or version. Stale or mismatched clearance returns HOLD and requires reassessment.

## 7. Geography and compliance data contract

The master geography dictionary is reference data. It retains canonical country/territory codes and aliases. A transaction-specific restriction is stored separately with:
- deal ID and immutable deal version ID;
- canonical geography ID/code and matched alias;
- scope (origin, destination, transit, parties, banks, carriers, end user or other relevant node);
- reason and decision reference;
- policy/source version and effective date;
- evidence references, author, reviewer/approver and audit event.

Invalid, ambiguous, stale or unverified restriction inputs produce HOLD. A deal-level exclusion never deletes or globally disables a country in the master dictionary. Legal and sanctions review remains transaction-specific and must be performed by qualified personnel.

## 8. Canonical status crosswalk

| Existing vocabulary | Canonical target | Migration rule |
|---|---|---|
| Product: CATEGORY_ONLY | record_status=ACTIVE; evidence_status=NOT_PROVIDED; publication_status=INTERNAL_ONLY unless separately approved | Category taxonomy only; not an offer |
| Product: SPECIFICATION_DRAFT | record_status=DRAFT; evidence_status=PENDING | Preserve incomplete specification |
| Product: REVIEWED | record_status=UNDER_REVIEW or ACTIVE only after explicit decision; evidence_status must be independently assigned | Do not equate review with verified evidence |
| Product: VERIFIED_FOR_INTERNAL_USE | record_status=ACTIVE; evidence_status=VERIFIED; publication_status=INTERNAL_ONLY | Keep public approval separate |
| Counterparty: NEW / LEAD | onboarding_status=LEAD | No identity or capability inference |
| CONTACTED | onboarding_status=CONTACTED | Contact does not imply identity verification |
| IDENTITY_CHECK / IDENTITY_PENDING | onboarding_status=IDENTITY_REVIEW; identity_evidence_status=PENDING | Verification is a separate dimension |
| CAPABILITY_CHECK / UNDER_DUE_DILIGENCE | onboarding_status=CAPABILITY_REVIEW or COMPLIANCE_REVIEW according to assigned task | Preserve task-level evidence |
| APPROVED_FOR_SPECIFIC_DEAL / APPROVED_FOR_DEFINED_SCOPE | onboarding_status=APPROVED_FOR_DEFINED_SCOPE plus explicit deal approval record | Never global approval |
| Trade request: QUALIFICATION / COMPLETENESS_REVIEW | COMPLETENESS_REVIEW | Preserve missing-field checklist |
| IDENTITY_REVIEW | IDENTITY_REVIEW | Preserve reviewer and evidence |
| COMMERCIAL_REVIEW / MATCHING / OFFER_REQUESTED | COMMERCIAL_REVIEW with separate activity/event type | Do not lose negotiation history |
| TRANSACTION_SCREENING / COMPLIANCE_HOLD | TRANSACTION_SCREENING or ON_HOLD | HOLD is not clearance |
| QUALIFIED / APPROVED_TO_NEGOTIATE | QUALIFIED only after required gates pass | Not a contract or order |
| CONVERTED_TO_DEAL | CONVERTED_TO_DEAL with linked Deal ID | Keep request immutable |

This crosswalk is a proposed normalization map. Existing values must not be bulk-migrated until the data owner approves field semantics and a reversible migration plan.

## 9. Dashboard module mapping

The future internal dashboard should present operational views over the canonical records, not create parallel data stores:

1. Overview — aggregate counts and aged work queues; no unsupported performance claims.
2. Product Register — product records, specification versions and evidence state.
3. Counterparty Register — legal entities, sites, contacts and scoped review state.
4. Buyer / Demand Pipeline — buyer-side requests and qualification events; a filtered view of counterparties and requests, not a duplicate master.
5. Supplier / Supply Pipeline — seller-side offers and capability evidence; a filtered view, not a duplicate master.
6. Trade Requests — intake, completeness, assignment and conversion.
7. Deal Workspace — immutable versions, parties, product lines, milestones and decision history.
8. Deal Economics — version-bound assumptions, sources, currencies, units and sensitivity cases.
9. Trade Control Center — transaction-specific geography and compliance checks, never a global country blacklist.
10. Evidence & Audit — protected evidence metadata, access history and append-only decision events.

Navigation, saved filters and role-specific views may differ, but each module must resolve to the same canonical record IDs and permissions.

## 10. API contract gaps to close before implementation

The current OpenAPI 0.1 draft is a placeholder contract. Before backend implementation, expand and validate:
- explicit read-by-ID and update operations with optimistic concurrency;
- lifecycle transition commands with server-side authorization and reason codes;
- evidence metadata and secure upload/download initiation (private storage only);
- deal and immutable version retrieval, comparison and audit history;
- scoped screening/restriction create, read and reassessment operations;
- pagination, filtering, sorting, rate limits and consistent error schema;
- idempotency for create/transition commands;
- audit correlation IDs and traceable actor context;
- 401/403/404/409/422/429/5xx semantics and fail-closed behavior;
- schema examples and automated OpenAPI lint/contract tests.

Do not expose internal endpoints to the public website until a separate public-intake threat model and data-controller/legal review are approved. The placeholder `api.example.invalid` remains non-operational.

## 11. Dashboard acceptance gates

Before a synthetic-data prototype is accepted:
- every module maps to a canonical entity or derived view;
- no duplicate supplier, buyer or counterparty master is introduced;
- statuses are displayed as separate workflow/evidence/publication dimensions;
- all amounts and quantities show currency/unit and source timestamp;
- missing values display UNKNOWN / NOT_PROVIDED, not zero;
- country reference data remains complete when one deal is restricted;
- all deal clearances bind to exact deal/version/snapshot/policy;
- synthetic records are visibly marked DEMO / TEST;
- role-based views and denied-access states are demonstrated without real data;
- mobile layout, keyboard navigation and accessible text scaling are tested.

## 12. Implementation sequence

1. Review this crosswalk alongside ITG-REG-001, ITG-BE-001, the OpenAPI draft, ITG-OPS-HANDBOOK-001 and Control Center acceptance documents.
2. Obtain a named data owner and approve canonical vocabularies and field semantics.
3. Reconcile the OpenAPI contract and add lint/contract tests.
4. Approve data-controller/operator, provider, privacy, security and retention decisions.
5. Implement isolated synthetic-data prototype and role-based UX.
6. Complete negative authorization, concurrency, audit, privacy and security tests.
7. Obtain written approvals before any live data, pilot or production use.

## 13. Governance statement

This document is a working design proposal. It is not an approved policy, legal opinion, compliance clearance, delegation of authority, production schema or evidence of operational capability. Any migration, backend implementation, live data processing or go-live requires explicit ownership, formal approval and verifiable acceptance evidence.
