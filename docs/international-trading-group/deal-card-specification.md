# ITG Full Trading Deal Card — data and workflow specification

**Document ID:** ITG-DEAL-CARD-001  
**Version:** 0.1 · 18 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT IMPLEMENTED  
**Owner:** ZHAKIN TEAM · INTERNATIONAL TRADING GROUP  
**Scope:** canonical working card for one qualified trade case and its immutable DealVersion snapshots.

> This is a design specification and blank data contract. It does not create a live form, database, secure evidence vault, screening service, financial approval or transaction authority. Real deal records and source documents must not be stored in this public repository.

## 1. Purpose

The Full Trading Deal Card is the single structured source for qualification, evidence collection, deal control, economics, analytical review and the two-document report package:

1. PDF Analytical Report under ITG-REPORT-001.
2. Separate ZHAKIN TEAM Written Conclusion.

The card must preserve a clear chain:

`Trade Request → Qualified Deal → Immutable DealVersion → Evidence & Gates → Economics → Report Package → Approval / HOLD / DECLINE`

A request is not automatically a deal; a completed card is not proof of verification; a report is not transaction clearance.

## 2. Card identity and lifecycle

Required identity fields:

A Deal Card is instantiated only after a TradeRequest passes the documented completeness and qualification criteria. Before conversion, the request remains in the TradeRequest register; it must not be represented as a Deal Card with a provisional or fabricated Deal ID / DealVersion. The `intake` object below preserves provenance from the originating request after conversion.

- `request_id`: originating enquiry / offer reference.
- `deal_id`: stable transaction container ID, assigned only after qualification.
- `deal_version_id` and `deal_version_no`: immutable snapshot identity.
- `snapshot_hash`: server-calculated hash of canonical material terms.
- `record_status`: QUALIFIED / ON_HOLD / DECLINED / ACTIVE_REVIEW / CLOSED. Pre-qualification states (INTAKE / INCOMPLETE / QUALIFICATION) belong to the separate TradeRequest lifecycle and are not valid Deal Card states.
- `created_at`, `updated_at`, `created_by`, `owner_id`.
- `change_reason` and `supersedes_version_id` for a new material version.

No browser/client-supplied ID, version, hash, verification status or approval is authoritative. The server assigns identifiers and calculates hashes.

## 3. Required card sections

### A. Intake and mandate
Request channel, received date, source reference, request type (BUYER_REQUEST / SELLER_OFFER / PARTNERSHIP), requested scope, contact role, completeness status, assigned owner, next action and target date. Public intake must collect only minimum non-sensitive business enquiry data.

### B. Transaction parties and roles
Seller, buyer, intermediaries, agents, brokers, principals, end user, payer, payee, consignee and notify party. Each party is a reference to a Counterparty record with legal name, jurisdiction, registry reference and verification scope. Preserve the role chain; flag undisclosed intermediaries and mismatched payment parties. Do not place raw passports, full UBO files or confidential KYC documents in the card.

### C. Product and specification
Commodity, commercial name, validated HS code (or UNVALIDATED), grade, specification version, quality parameters, origin, production source, packaging, quantity, unit, tolerance, shipment frequency, certificates required and product-control questions. A commodity name alone is not a complete specification.

### D. Quantity, price and commercial terms
Quantity range and unit; currency; price basis and dated benchmark/source; premium/discount; Incoterms® rule, edition and named place; delivery window; contract duration; payment terms; title and risk transfer; commissions and other disclosed fees. Unknown values remain null with an explicit missing-item record, never zero.

### E. Geography and route
Country of origin, export country, destination, transit jurisdictions, loading/discharge points, route sequence, end user and end use, proposed carriers, terminals, vessel where relevant, insurers and service providers. All restrictions and screening outcomes bind to the exact DealVersion. An exclusion for Iran or any other jurisdiction in one transaction must never become a global country-list exclusion.

### F. Banking and payment flow
Payer, payee, remitting/intermediary/beneficiary banks, account jurisdiction, currency, payment instrument, source-of-funds review reference and payment sequence. Store only opaque protected-record references and minimum permitted metadata in the card; never store account numbers, credentials or bank statements in Git, public pages or client-side storage.

### G. Supply and execution capability
Supplier capacity, evidence of control/availability, production/stock position, allocation, inspection, loading capacity, delivery schedule, prior performance and dependencies. Distinguish seller assertion from independently verified evidence.

### H. Deal economics
Price source/date, product cost, inland logistics, port/terminal, freight, insurance, inspection, financing, duties/taxes where appropriately assessed, commissions, FX assumptions, working capital, payment timing, gross/net margin, break-even and downside/base/upside scenarios. Every input has currency, unit, date, source and evidence status. Do not calculate a definitive margin from incomparable or missing inputs.

### I. Evidence register
Evidence ID, subject, source/issuer, acquisition method, received/observed/validity dates, deal/version scope, access class, content hash or protected storage reference, reviewer, verification scope and status. Canonical statuses: RECEIVED, PENDING_REVIEW, VERIFIED, REJECTED, EXPIRED, SUPERSEDED. RECEIVED is never equivalent to VERIFIED.

### J. Control gates A–H
A Intake & mandate; B Counterparty; C Product & origin; D Country, sanctions & export controls; E Route & services; F Banking & funds; G Economics & legal; H Approval. Each decision records status (NOT ASSESSED / PASS / HOLD / FAIL), reviewer, timestamp, exact DealVersion, policy version, evidence references, conditions, expiry and reason. NOT ASSESSED is not PASS. Critical FAIL cannot be offset by a score.

### K. Risk and open-item registers
Risk ID, category, description, evidence, likelihood/impact where supportable, severity, mitigation, owner, due date, residual status. Open items carry required evidence/action, responsible party, deadline, blocking/non-blocking classification and closure evidence.

### L. Report and conclusion hand-off
Report ID, Conclusion ID, package ID/revision, ITG-REPORT-001 version, template version, evidence cut-off, evidence-set hash, snapshot hash and QA statuses. Both documents must bind to the same immutable DealVersion and frozen evidence set. A mismatch blocks issue.

### M. Decision and audit trail
Separate analytical recommendation (CONTINUE / HOLD / DECLINE), gate decisions, formal approval status and card lifecycle. Append-only events capture actor, action, timestamp, before/after references, reason and affected version. A recommendation cannot override mandatory gate HOLD/FAIL or create formal approval.

## 4. Material changes that require a new DealVersion

A new immutable version is required when a material attribute changes, including parties/ownership/authority; product, specification, HS code or origin; quantity, tolerance, price, currency or payment terms; destination, end user/end use, transit or route; bank, payer, payee or payment path; carrier, terminal, insurer; Incoterms® rule/edition/place; or material legal/contractual role.

The previous snapshot and decisions remain in history. All affected gates must be reassessed. Old approvals do not automatically carry forward.

## 5. Required completeness gates before conversion to Deal

A request may be converted only when the team can identify the commercial purpose, at least one principal party and its role, product/service scope, indicative quantity or an explicit reason it is unknown, origin/destination or an explicit unknown, proposed commercial basis, source and owner. Incomplete requests remain INCOMPLETE / ON_HOLD with a named next action. Qualification does not mean compliance clearance.

## 6. Validation and fail-closed rules

- Required identity/version fields missing or inconsistent → reject snapshot creation.
- Material term changed without new version → reject update.
- Evidence status unsupported by reviewer/source/scope → keep PENDING_REVIEW.
- Gate decision bound to another DealVersion or stale policy → HOLD.
- Missing economics input → null + open item; never silently substitute zero.
- Unclear party/payment chain or undisclosed intermediary → HOLD pending clarification.
- Restricted source document in public repository/client storage → security incident; block publication.
- Report/conclusion hash or version mismatch → block package issue.
- Any single-deal geography restriction must remain scoped to that DealVersion.

## 7. Data protection and operational boundary

The repository may contain only blank templates, synthetic fixtures and non-confidential standards. Completed cards, KYC/UBO evidence, banking details, contracts, pricing proposals and counterparty screening results belong in an approved private system with access control, encryption, retention rules and audit logs. No public form or production backend is implied by this specification.

## 8. Acceptance criteria

- [ ] Card fields cover A–M and map to the report's 21 sections.
- [ ] Request, Deal and DealVersion remain distinct records.
- [ ] Server controls ID, version, snapshot hash and authorization.
- [ ] Evidence and gates are version-bound and traceable.
- [ ] Economics inputs carry units, currencies, dates and provenance.
- [ ] Missing values remain explicit; no false zero or inferred PASS.
- [ ] Restricted banking/KYC content is reference-only.
- [ ] Deal-specific geography rules cannot mutate global reference data.
- [ ] Report and conclusion share one frozen package binding.
- [ ] Audit events are append-only; material changes create new versions.
- [ ] Synthetic tests pass before any implementation proposal.
- [ ] Human, legal, compliance and security approvals remain separate and explicit.

## 9. Implementation sequence

1. Approve the field dictionary and role model.
2. Validate JSON Schema and synthetic fixtures.
3. Map every card field to canonical Register / DealVersion records.
4. Design protected API and access-control tests.
5. Build an isolated non-production prototype with synthetic data only.
6. Complete security, privacy, legal and operational review before considering any live data.
