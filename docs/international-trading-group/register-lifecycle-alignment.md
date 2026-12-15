# ITG Register & Lifecycle Alignment — Canonical Data Contract

**Document ID:** ITG-REG-ALIGN-001  
**Version:** 0.2 · 14 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT OPERATIONAL  
**Scope:** Reconciliation of the product, counterparty and trade-request registers, protected-register architecture, commercial operations handbook and future Trade Control Center.  
**Dependency:** Documentation only; no runtime implementation is included.

## 1. Purpose and decision boundary

The ITG design package contains overlapping but non-identical field names and status vocabularies. This document proposes one canonical contract so the public information architecture, internal operating model, API and future dashboard do not evolve as incompatible systems.

This is a design crosswalk. It does not approve business policy, authorize live personal or counterparty data collection, or establish a deployed schema. No backend, database, authentication, evidence storage or production endpoint is created.

## 2. Canonical design rules

1. **Separate lifecycle from evidence.** Workflow status, evidence quality and publication eligibility are independent dimensions. Never compress them into one generic VERIFIED flag.
2. **Separate entity from transaction.** A legal entity, site, person, product, offer, request, deal and immutable deal version are distinct records.
3. **Scope approvals.** Counterparty approval identifies the deal, role, product/scope, reviewer, evidence, decision date and expiry. It is not universal endorsement.
4. **Preserve provenance.** Material values carry source, observed/received date, reviewer and confidence or verification state where relevant.
5. **Make unknown explicit.** Missing information is UNKNOWN / NOT_PROVIDED, not zero, false, inferred or silently defaulted.
6. **Fail closed.** Missing mandatory evidence, ambiguous restrictions, failed integrations or stale clearance cannot produce PASS.
7. **Keep geography reference data complete.** Deal restrictions attach to an immutable deal version; they do not mutate the master country dictionary or propagate to unrelated deals.
8. **Protect sensitive data.** Private records, contact details, ownership information, quotations, bank data and screening outcomes remain in an approved protected system.

## 3. Product Register

### 3.1 Independent status dimensions

- `record_status`: DRAFT, UNDER_REVIEW, ACTIVE, SUSPENDED, ARCHIVED.
- `evidence_status`: NOT_PROVIDED, PENDING, PARTIALLY_VERIFIED, VERIFIED, EXPIRED, REJECTED.
- `publication_status`: INTERNAL_ONLY, PUBLIC_SUMMARY_PENDING, PUBLIC_SUMMARY_APPROVED, NOT_PUBLISHABLE.

The dimensions are independent. An ACTIVE internal product record may still have evidence_status=PENDING and publication_status=INTERNAL_ONLY. It is not thereby an offerable or available product.

### 3.2 Canonical fields

- `product_id`, `category_code`, `product_name`, optional `product_variant`;
- `specification_version` and structured measurable attributes;
- `unit_of_measure`; every quantity includes unit and tolerance;
- `hs_code` and `hs_code_status` (PROVISIONAL / VERIFIED / NOT_PROVIDED);
- `origin_country` and evidence reference/verification state where known;
- production period or harvest year where applicable;
- packaging, storage requirements, applicable standards and regulatory requirements;
- the three status dimensions, record owner and timestamps;
- protected evidence references (IDs/metadata, never public file URLs).

A category-only catalogue entry is not an offer. Availability, quantity, price, origin, supplier authority and shipment window are offer- or deal-specific and require current evidence.

## 4. Counterparty Register

### 4.1 Independent status dimensions

- `onboarding_status`: LEAD, CONTACTED, IDENTITY_REVIEW, CAPABILITY_REVIEW, COMPLIANCE_REVIEW, APPROVED_FOR_DEFINED_SCOPE, ON_HOLD, REJECTED, DORMANT, ARCHIVED.
- `identity_evidence_status`: NOT_PROVIDED, PENDING, VERIFIED, EXPIRED, REJECTED.
- `capability_evidence_status`: NOT_PROVIDED, PENDING, VERIFIED, EXPIRED, REJECTED.
- `compliance_review_status`: NOT_STARTED, IN_REVIEW, HOLD, CLEARED_FOR_DEFINED_SCOPE, REJECTED, EXPIRED.

Do not collapse these dimensions into a trust score. CLEARED_FOR_DEFINED_SCOPE is a dated review outcome, not a guarantee or blanket approval.

### 4.2 Entity boundaries

Maintain separate records for:
- `counterparty` — legal entity master;
- `counterparty_site` — registered, production, storage, office or loading location;
- `counterparty_contact` — professional contact and authority evidence;
- `ownership_link` — ownership relationship, subject to lawful collection;
- `counterparty_capability` — evidenced role, product, capacity, site and period;
- `evidence_item` — issuer, type, dates, source, hash and verification;
- `screening_event` — scope, source, timestamp, reviewer, policy version and result;
- `counterparty_deal_approval` — deal/version-specific role and approval.

Minimum master fields include `counterparty_id`, legal name, registration jurisdiction, registration number where available, legal form where known, official source, record owner and timestamps. Addresses, contacts, ownership and documents are protected fields.

Every approval is bound to `deal_id`, `deal_version_id`, approved role, product/scope, evidence set, decision owner, timestamp and review/expiry date. Material changes invalidate the affected review.

## 5. Trade Request Register

### 5.1 Lifecycle

`RECEIVED → COMPLETENESS_REVIEW → IDENTITY_REVIEW → COMMERCIAL_REVIEW → TRANSACTION_SCREENING → QUALIFIED`

Alternative outcomes at applicable gates: `INCOMPLETE`, `ON_HOLD`, `DECLINED`, `CLOSED` or `CONVERTED_TO_DEAL`.

A request is not a deal, order, contract, confirmed buyer demand or confirmed seller offer. Conversion creates a separate Deal record and preserves the source request and its history.

### 5.2 Canonical fields

- `request_id`, `received_at`, `source_channel`, `request_direction` (BUY_REQUEST / SELL_OFFER);
- submitting legal entity, jurisdiction, professional contact reference and authority status;
- requested product, specification/version and acceptable tolerances;
- quantity, unit, tolerance and frequency; missing values remain UNKNOWN;
- delivery window, origin, destination and known transit nodes;
- Incoterms edition, rule and named place before comparable pricing;
- packaging, inspection, documentary and regulatory requirements as applicable;
- target price/currency/validity only when supplied, with source and timestamp;
- intended end use/end user where applicable, through an approved protected workflow;
- evidence references, assigned owner, next action, due date and status history;
- `linked_deal_id` only after qualified conversion.

Public website forms must not collect passports, personal banking data, UBO files or confidential contracts.

## 6. Deal and immutable version contract

A Deal is the commercial case container. Each material change to parties, ownership, product, specification, quantity, price basis, currency, origin, destination, transit, bank, carrier, insurer, end user, end use or contractual role creates a new immutable `deal_version`.

Minimum controls:
- `deal_id`, `deal_version_id`, monotonically increasing version number;
- canonical snapshot and cryptographic snapshot hash;
- change reason, actor, timestamp and source references;
- policy version and review state;
- prior-version relationship;
- clearance references bound to exact deal ID, version ID, snapshot hash and policy version.

A clearance for one version cannot be reused for another deal or version. Stale or mismatched clearance returns HOLD and requires reassessment.

## 7. Geography and compliance contract

The master geography dictionary is reference data and retains canonical country/territory codes and aliases. A transaction-specific restriction is stored separately with:
- deal ID and immutable deal version ID;
- canonical geography code and matched alias;
- scope (origin, destination, transit, parties, banks, carriers, end user or other relevant node);
- reason and decision reference;
- policy/source version and effective date;
- evidence references, author, reviewer/approver and audit event.

Invalid, ambiguous, stale or unverified restriction inputs produce HOLD. A deal-level exclusion never deletes or globally disables a country in the master dictionary. Legal and sanctions review remains transaction-specific and must be performed by qualified personnel.

## 8. Status crosswalk

| Existing vocabulary | Canonical target | Migration rule |
|---|---|---|
| Product: CATEGORY_ONLY | ACTIVE / NOT_PROVIDED / INTERNAL_ONLY | Category taxonomy only; not an offer |
| Product: SPECIFICATION_DRAFT | DRAFT / PENDING | Preserve incomplete specification |
| Product: REVIEWED | UNDER_REVIEW or ACTIVE only after explicit decision | Review is not evidence verification |
| Product: VERIFIED_FOR_INTERNAL_USE | ACTIVE / VERIFIED / INTERNAL_ONLY | Keep public approval separate |
| Counterparty: NEW / LEAD | onboarding_status=LEAD | No identity or capability inference |
| CONTACTED | onboarding_status=CONTACTED | Contact does not imply identity verification |
| IDENTITY_CHECK / IDENTITY_PENDING | IDENTITY_REVIEW / PENDING | Keep verification separate |
| CAPABILITY_CHECK / UNDER_DUE_DILIGENCE | CAPABILITY_REVIEW or COMPLIANCE_REVIEW | Preserve task-level evidence |
| APPROVED_FOR_SPECIFIC_DEAL | APPROVED_FOR_DEFINED_SCOPE plus deal approval record | Never global approval |
| Trade request: QUALIFICATION / COMPLETENESS_REVIEW | COMPLETENESS_REVIEW | Preserve missing-field checklist |
| COMMERCIAL_REVIEW / MATCHING / OFFER_REQUESTED | COMMERCIAL_REVIEW plus activity event | Do not lose negotiation history |
| TRANSACTION_SCREENING / COMPLIANCE_HOLD | TRANSACTION_SCREENING or ON_HOLD | HOLD is not clearance |
| QUALIFIED / APPROVED_TO_NEGOTIATE | QUALIFIED only after required gates pass | Not a contract or order |
| CONVERTED_TO_DEAL | CONVERTED_TO_DEAL with linked Deal ID | Keep request immutable |

This is a proposed normalization map. Do not bulk-migrate existing values until the data owner approves semantics and a reversible migration plan.

## 9. Dashboard module mapping

The future dashboard presents operational views over canonical records, not parallel data stores:

1. Overview — aggregate counts and aged work queues; no unsupported performance claims.
2. Product Register — product records, specification versions and evidence state.
3. Counterparty Register — legal entities, sites, contacts and scoped review state.
4. Buyer / Demand Pipeline — filtered views of counterparties and requests, not a duplicate master.
5. Supplier / Supply Pipeline — filtered views of counterparties and offers, not a duplicate master.
6. Trade Requests — intake, completeness, assignment and conversion.
7. Deal Workspace — immutable versions, parties, product lines, milestones and decision history.
8. Deal Economics — version-bound assumptions, sources, currencies, units and sensitivity cases.
9. Trade Control Center — transaction-specific geography and compliance checks, never a global country blacklist.
10. Evidence & Audit — protected evidence metadata, access history and append-only decision events.

All modules resolve to the same canonical record IDs and permissions. Navigation and role-specific views may differ.

## 10. API gaps before implementation

The current OpenAPI draft is a placeholder. Before backend implementation, specify and validate:
- read-by-ID and update operations with optimistic concurrency;
- lifecycle transition commands with server-side authorization and reason codes;
- evidence metadata and secure upload/download initiation (private storage only);
- deal/version retrieval, comparison and audit history;
- scoped screening/restriction create, read and reassessment operations;
- pagination, filtering, sorting, rate limits and consistent error schema;
- idempotency for create/transition commands;
- audit correlation IDs and traceable actor context;
- 401/403/404/409/422/429/5xx semantics and fail-closed behavior;
- schema examples and automated OpenAPI lint/contract tests.

Do not expose internal endpoints to the public website before a separate public-intake threat model and data-controller/legal review. The placeholder `api.example.invalid` remains non-operational.

## 11. Dashboard acceptance gates

Before accepting a synthetic-data prototype:
- every module maps to a canonical entity or derived view;
- no duplicate supplier, buyer or counterparty master exists;
- workflow, evidence and publication statuses are displayed separately;
- amounts and quantities show currency/unit and source timestamp;
- missing values display UNKNOWN / NOT_PROVIDED, not zero;
- country reference data remains complete when one deal is restricted;
- clearances bind to exact deal/version/snapshot/policy;
- synthetic records are visibly marked DEMO / TEST;
- role-based views and denied-access states are demonstrated without real data;
- mobile layout, keyboard navigation and accessible text scaling are tested.

## 12. Implementation sequence

1. Review this crosswalk against the public-register specification, protected-register architecture, OpenAPI draft, operations handbook and Control Center acceptance documents.
2. Name a data owner and approve canonical vocabularies and field semantics.
3. Reconcile the OpenAPI contract and add lint/contract tests.
4. Approve data-controller/operator, provider, privacy, security and retention decisions.
5. Implement an isolated synthetic-data prototype and role-based UX.
6. Complete negative authorization, concurrency, audit, privacy and security tests.
7. Obtain written approvals before any live data, pilot or production use.

## 13. Governance statement

This document is a working design proposal. It is not an approved policy, legal opinion, compliance clearance, delegation of authority, production schema or evidence of operational capability. Migration, backend implementation, live data processing and go-live require explicit ownership, formal approval and verifiable acceptance evidence.
