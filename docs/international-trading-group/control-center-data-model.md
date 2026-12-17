# International Trade Control Center — canonical data model

**Document ID:** ITG-DATA-001  
**Version:** 0.2 · 17 декабря 2026 года  
**Status:** WORKING DESIGN — NOT APPROVED — NOT DEPLOYED. Physical database and migrations do not exist.

## 1. Canonical design principles

- Each record has UUID, created_at, updated_at, actor/provenance and schema version.
- Facts, assertions, assessments, decisions and approvals are distinct data types.
- A material assertion references Evidence or an explicit missing/assumption state.
- Request, Counterparty, Product, Offer, Deal and DealVersion are separate entities.
- DealVersion is an immutable snapshot. Material changes create a new version.
- GateDecision and Approval bind to one exact DealVersion and relevant policy version.
- Lifecycle, evidence quality, gate outcome, approval, publication eligibility and access classification remain separate dimensions.
- Unknown values are explicit; no silent zero/false/default.
- Real KYC/UBO, personal, banking and confidential transaction files remain in approved protected storage, never in Git or synthetic test data.

## 2. Canonical entities and relationships

| Entity | Core attributes | Relationships |
|---|---|---|
| TradeRequest | request_id, direction, source, received_at, applicant_ref, lifecycle_status, owner_id | RequestParty, BuyerDemand, SupplierOffer, Evidence, Deal |
| RequestParty | request_id, counterparty_id or declared_party_ref, role, authority_claim | TradeRequest, Counterparty |
| Counterparty | counterparty_id, legal_name, jurisdiction, entity_type, onboarding_status | Site, Contact, OwnershipLink, Capability, Evidence, Deals |
| Site | site_id, counterparty_id, address_ref, site_type, status | Counterparty, Evidence |
| Contact | contact_id, counterparty_id, business_role, authority_status, protected_contact_ref | Counterparty, Evidence |
| OwnershipLink | ownership_link_id, counterparty_id, owner_ref, control_basis, review_status | Counterparty, Evidence |
| Product | product_id, category_code, commercial_name, record_status, evidence_status, publication_status | ProductSpecification, Evidence |
| ProductSpecification | specification_id, product_id, version, attributes, unit, tolerance, hs_code, origin_ref | Product, DealVersion, Evidence |
| SupplierOffer | offer_id, supplier_id, product_id, quantity_basis, price_basis, currency, validity, status | TradeRequest, Deal, Evidence |
| BuyerDemand | demand_id, buyer_id, product_id, quantity, unit, delivery_window, status | TradeRequest, Deal, Evidence |
| Deal | deal_id, deal_code, owner_id, source_request_id, current_version_id, lifecycle_status | DealVersion, Parties, Models |
| DealVersion | deal_version_id, deal_id, version_no, snapshot, snapshot_hash, change_reason, created_at | Deal, GateDecision, Approval, Report |
| DealParty | deal_version_id, counterparty_id, role, contracting_role, authority_scope | DealVersion, Counterparty, Evidence |
| Route | route_id, deal_version_id, origin, destination, transit_nodes, mode, service_providers | DealVersion, Evidence |
| DealRestriction | restriction_id, deal_id, deal_version_id, geo_id, scope, reason, effective_period, policy_version | DealVersion, Evidence, AuditEvent |
| Evidence | evidence_id, type, source, received_at, observed_at, valid_until, classification, storage_ref, status, verification_scope | Domain records, GateDecision |
| GateDecision | decision_id, deal_version_id, gate_type, status, reviewer_id, decision_at, valid_until, policy_version | Evidence, AuditEvent |
| FinancialModel | model_id, deal_version_id, model_version, base_currency, status, assumptions | CostLine, FXRate, Scenario |
| CostLine | cost_line_id, model_id, category, amount, currency, unit_basis, source_ref | FinancialModel, Evidence |
| FXRate | fx_rate_id, model_id, pair, rate, source, observed_at | FinancialModel, Evidence |
| Scenario | scenario_id, model_id, name, assumptions, result_ref | FinancialModel |
| Approval | approval_id, deal_version_id, decision, approver_id, conditions, expiry, authority_ref | GateDecision, AuditEvent |
| Shipment / Milestone | milestone_id, deal_version_id, type, planned_at, actual_at, status | Evidence |
| AnalyticalReport | report_id, deal_version_id, standard_version, report_status, issued_at, author_id | Evidence, Conclusion |
| Conclusion | conclusion_id, report_id, deal_version_id, status, text_ref, issued_at, approver_ref | AnalyticalReport |
| AuditEvent | event_id, actor_id, action, entity_type, entity_id, before_hash, after_hash, timestamp, correlation_id, reason | All protected records |

## 3. Canonical status dimensions

Do not use one generic status field for different questions.

- Lifecycle status: where a Request, Counterparty, Deal or Report is in its workflow.
- Evidence status: RECEIVED, PENDING_REVIEW, VERIFIED, REJECTED, EXPIRED, SUPERSEDED.
- Report evidence label: VERIFIED, PROVIDED / NOT INDEPENDENTLY VERIFIED, PRELIMINARY, ASSUMPTION, NOT PROVIDED, NOT CHECKED, CONFLICTING, EXPIRED / SUPERSEDED.
- Gate status: NOT ASSESSED, PASS, HOLD, FAIL.
- Approval status: PENDING, APPROVED, APPROVED_WITH_CONDITIONS, REJECTED, EXPIRED, SUPERSEDED.
- Publication status: INTERNAL_ONLY, PUBLIC_SUMMARY_PENDING, PUBLIC_SUMMARY_APPROVED, NOT_PUBLISHABLE.
- Access classification: PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED.

A received document is not verified. NOT ASSESSED is not PASS. An approval is not a counterparty-wide endorsement.

## 4. Versioning and decision validity

Deal is a stable case identity. DealVersion is an immutable snapshot of all material commercial, party, product, route, payment and contracting terms.

A new DealVersion is required for changes to parties, UBO/control, authority, product/specification, HS/CN classification, origin, end user/end use, quantity, price, currency, delivery window, Incoterms® 2020/named place, route, carrier, insurer, bank, payer, payee or contracting role.

GateDecision, Approval, FinancialModel and AnalyticalReport must reference the exact DealVersion. A prior decision remains in the audit trail but is not automatically valid for a new version. Reassessment is explicit and records reviewer, scope, reason, policy version and date.

A deal-specific geographic restriction is attached to the exact DealVersion and never changes the master geography dictionary or affects unrelated deals.

## 5. Referential and transaction integrity

- Every DealVersion references an existing Deal and valid canonical entities.
- Every Deal references its source Request when one exists; Request remains immutable after conversion.
- GateDecision requires deal_version_id, gate_type, status, reviewer, decision time and evidence/justification reference.
- Approval cannot be created when mandatory gates are HOLD, FAIL, NOT ASSESSED, stale or mismatched to the current version.
- An approver must have server-validated authority and cannot approve their own restricted review where segregation is required.
- Financial conversion requires currency, rate, source and observed timestamp.
- Shipment/milestone execution records require the applicable approval state.
- Evidence expiration or supersession triggers reassessment of dependent decisions; it does not silently delete history.
- Concurrent edits use optimistic concurrency (ETag / If-Match or equivalent); conflict returns 409.
- State transitions are server-side commands with actor, reason and audit event.

## 6. Security and storage boundaries

Registration identifiers, tax numbers, banking details, contact data, UBO records and source documents are protected values or opaque references held in separately approved storage. General lists and dashboard aggregates must not expose them.

Evidence files are stored in private object storage with encryption, malware scanning, MIME/signature validation, access checks and short-lived signed retrieval URLs. The database stores opaque references and minimum metadata. Audit events must not contain file contents, credentials or secrets.

The public website remains a static presentation layer. No browser-side local storage, public JSON, GitHub Pages file or unauthenticated endpoint is an acceptable internal register.

## 7. Synthetic data and testing

Use synthetic entities only, with TEST prefixes and .invalid domains. Never use real company names, contacts, registration numbers, documents, personal details or bank data in prototype fixtures.

Required negative tests:
- direct object access by unauthorized role;
- attempt to read/export restricted evidence;
- self-approval;
- stale DealVersion decision reuse;
- expired/superseded evidence;
- failed compliance adapter;
- duplicate/idempotency conflict;
- concurrent version update;
- deal-specific restriction attempting to mutate global geography;
- report issue while required gates remain unresolved.

## 8. Decisions before physical schema

Before database design and migrations, the data owner must approve canonical entity ownership and master-source rules; deduplication; country, currency, unit, HS/CN and product taxonomies; lawful basis, data controller/operator and data residency; role/permission matrix and segregation of duties; retention, deletion, legal hold and export rules; integrations and failure behavior; audit integrity, backup, restore and incident response; API contract, migration strategy and rollback.

**This model is a working design, not a deployed schema or authorization to process live data.**
