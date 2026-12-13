# ITG Public & Internal Registers — Data Specification

**Document ID:** ITG-REG-001  
**Version:** 0.1 · 13 December 2026  
**Status:** DESIGN SPECIFICATION — NOT A DEPLOYED DATABASE  
**Owner:** INTERNATIONAL TRADING GROUP  
**Scope:** Product Register, Counterparty Register, Trade Request Register.

## 1. Purpose and system boundary

This document defines the minimum data model for three linked registers. The public INTERNATIONAL TRADING GROUP page may display product categories, explain partner onboarding and describe the request workflow. It must not expose private counterparty dossiers, personal data, beneficial ownership information, commercial quotations, banking details, transaction documents or screening results.

The current website implementation is an informational front-end only. It does not provide authentication, database persistence, file upload, automated screening, partner accounts or transaction processing. No real supplier, buyer, product stock, quotation or trade request is represented as active.

## 2. Product Register — ITG-PRODUCT-REGISTER

### 2.1 Entity and fields

| Field | Type | Requirement | Notes |
|---|---|---|---|
| product_id | UUID / stable ID | Required | Internal immutable identifier |
| category_code | Controlled vocabulary | Required | GRAIN, OILSEEDS, PULSES, MILLING, FOOD_INGREDIENTS, AGRI_INPUTS |
| product_name | Text | Required | Standardized name |
| product_variant | Text | Optional | Grade, variety, processing type |
| specification | Structured attributes | Required before deal matching | Quality metrics and tolerances |
| hs_code | Text | Conditional | Mark provisional or verified; never infer silently |
| origin_country | ISO country code | Conditional | Actual origin only when evidenced |
| unit_of_measure | Controlled vocabulary | Required | MT, KG, L, unit, etc. |
| packaging | Text | Conditional | Bulk, bags, big bags, other |
| storage_requirements | Text | Optional | Temperature, humidity, handling |
| regulatory_requirements | Text | Optional | Market-specific certificates/permits |
| catalogue_status | Enum | Required | CATEGORY_ONLY, SPECIFICATION_DRAFT, REVIEWED, ARCHIVED |
| source_reference | Protected reference | Conditional | Evidence source and location |
| verified_at / verified_by | Date / user ID | Conditional | Required for REVIEWED |
| created_at / updated_at | Timestamp | Required | Audit metadata |

### 2.2 Initial category taxonomy

- Grain: wheat, barley, maize, rye, oats.
- Oilseeds and oils: sunflower, rapeseed, soybeans, vegetable oils.
- Pulses: peas, lentils, chickpeas, beans.
- Milling and food: flour, groats, grain-processing products, sugar.
- Agricultural ingredients: feed, meals and oilcakes.
- Agricultural inputs (future scope): fertilizers and other inputs, subject to separate legal and commercial approval.

A category entry is not a product offer. Availability, quantity, price, origin, seller authority and shipment window must be independently evidenced for each transaction.

## 3. Counterparty Register — ITG-COUNTERPARTY-REGISTER

### 3.1 Entity model

Separate legal entities from their sites, people, products, evidence and deal relationships. Never merge companies solely by similar names or shared branding.

Core entities:
- counterparties — legal entity master record;
- counterparty_sites — production, storage, office and loading locations;
- counterparty_contacts — professional contacts and authority records;
- ownership_links — parent entities and beneficial ownership relationships;
- counterparty_capabilities — roles, products, sites and evidenced capacity;
- evidence_items — issuer, document type, issue/expiry dates, source and verification state;
- screening_events — scoped checks, source, date, analyst and outcome;
- counterparty_deal_links — relationship to a specific deal and scope of approval;
- audit_events — append-only record of changes and decisions.

### 3.2 Minimum fields

| Field | Requirement |
|---|---|
| counterparty_id | Stable internal identifier |
| legal_name / trading_name | Legal name required; trading name optional |
| jurisdiction_of_registration | ISO country code |
| registration_number | Required where available from registry |
| registered_address | Protected field |
| website / corporate contacts | Source-backed |
| counterparty_role | Supplier, buyer, producer, processor, exporter, trader, agent, carrier, insurer, terminal or other |
| ownership / UBO | Protected; subject to lawful collection and access |
| authorized_representatives | Protected; verify mandate and signing authority |
| sites / facilities | Separate linked records |
| capabilities | Product, capacity, period and evidence |
| evidence_status | Per evidence item, not one blanket trust score |
| compliance_status | Scoped to check, jurisdiction, date and transaction |
| record_owner | Responsible internal user |
| next_review_at | Required for active records |

### 3.3 Status model

NEW → CONTACTED → IDENTITY_CHECK → CAPABILITY_CHECK → COMPLIANCE_REVIEW → APPROVED_FOR_SPECIFIC_DEAL.

Alternative terminal or pause states: ON_HOLD, REJECTED, ARCHIVED.

APPROVED_FOR_SPECIFIC_DEAL must reference a Deal ID, deal version, approved role, product/scope, decision owner, evidence, date and expiry/review date. It is not a universal endorsement and does not guarantee quality, solvency, performance or delivery.

## 4. Trade Request Register — ITG-TRADE-REQUEST-REGISTER

### 4.1 Core fields

| Field | Requirement |
|---|---|
| request_id | Unique immutable identifier |
| received_at / source_channel | Required |
| request_direction | BUY_REQUEST or SELL_OFFER |
| submitting_organization | Legal entity and jurisdiction |
| submitting_contact | Protected professional contact |
| authority_status | UNCHECKED, PENDING, VERIFIED, FAILED |
| requested_product / specification | Required |
| quantity / unit / tolerance | Required or explicitly UNKNOWN |
| delivery_window | Required or UNKNOWN |
| origin / destination / transit | Structured country/location nodes |
| incoterms_edition / named_place | Required before comparable pricing |
| packaging / inspection / documents | As applicable |
| target_price / currency | Optional, source and date required |
| payment_expectation | Protected; no banking details in public intake |
| evidence_references | Protected links and source dates |
| assigned_owner | Required after intake |
| request_status | Controlled lifecycle |
| linked_deal_id | Created only after intake qualification |
| audit_events | Append-only |

### 4.2 Lifecycle

RECEIVED → COMPLETENESS_REVIEW → IDENTITY_REVIEW → COMMERCIAL_REVIEW → TRANSACTION_SCREENING → QUALIFIED / ON_HOLD / DECLINED.

A qualified request may create a separate Deal record. A request, expression of interest or preliminary volume is not an order, contract or commitment.

### 4.3 Minimum intake checklist

- Legal entity and jurisdiction of registration.
- Submitter's role and authority.
- Buy request or sell offer.
- Product and measurable specification.
- Quantity, unit, delivery window and repeat frequency.
- Origin, destination and known transit points.
- Incoterms® edition and named place.
- Available evidence and source.
- Professional contact details.

Do not collect passports, personal banking data, UBO files or confidential contracts through the public website.

## 5. Transaction-level geography and compliance

Geographic screening is evaluated against a versioned transaction snapshot. The check must consider relevant parties, origin, destination, transit, sites, banks, carriers, insurers, vessels, end users and other transaction nodes as required by the applicable risk assessment.

A country restriction is a deal-scoped control, not a global deletion or permanent exclusion from the ITG geography reference data. Any restriction specified for one transaction must be attached to that transaction's ID/version and must not silently propagate to other deals or to the master country dictionary. The country reference dataset remains complete; legal permissibility must be determined for each transaction by qualified compliance/legal review.

Changes to a party, beneficial owner, product, origin, destination, route, bank, carrier, insurer, end user or contract role require reassessment of affected checks.

## 6. Privacy, security and access

- Public website: category taxonomy, process explanation and general partner guidance only.
- Internal register: authenticated role-based access; least privilege; MFA; encryption; audit logging; retention and deletion rules.
- Restricted evidence vault: identity documents, UBO records, contracts, bank details and screening evidence.
- No sensitive or identifiable counterparty records in the public Git repository.
- No operational use until legal basis, controller/operator, retention, access roles, security review and incident response are approved.

## 7. Website acceptance criteria

1. Three registers are visibly distinguished and linked from the ITG page.
2. Product taxonomy is presented as categories, not as available stock or offers.
3. Supplier and buyer dossiers are explicitly private and are not publicly listed.
4. Public intake routes users to the official reception channel; no non-functional form claims to submit or save data.
5. No real counterparties, prices, quantities or deals are fabricated.
6. Geography reference data is not globally restricted by a deal-specific control.
7. Mobile layout remains readable and interactive controls have a minimum 44 px target height.
8. Page states clearly that protected database, authentication and transaction processing are not yet deployed.

## 8. Implementation roadmap

- Phase 1 — public information architecture and controlled taxonomy (current front-end scope).
- Phase 2 — approve data controller/operator, lawful basis, roles and security architecture.
- Phase 3 — build protected backend, audit trail and restricted evidence storage.
- Phase 4 — validate with synthetic test records and independent security/privacy review.
- Phase 5 — authorize limited pilot only after written go-live approval.
