# INTERNATIONAL TRADING GROUP — Commercial Operations Handbook

**Document ID:** ITG-OPS-HANDBOOK-001  
**Version:** 0.1  
**Date:** 14 December 2026  
**Status:** WORKING INTERNAL DESIGN — NOT APPROVED — NOT OPERATIONAL  
**Owner:** ZHAKIN TEAM · INTERNATIONAL COMMERCE  
**Related specification:** ITG-REG-001 — Public & Internal Registers; Protected Registers Backend Architecture; Trade Control Center MVP & Acceptance.

## 1. Purpose

This handbook defines the proposed operating structure for the INTERNATIONAL TRADING GROUP commercial direction. It translates the public-facing concept into internal workstreams, evidence requirements, control points and data boundaries.

It does not establish a legal entity, brokerage, exchange, payment service, warehouse operator, carrier, customs representative or guarantee of supply. Contractual roles and legal responsibility must be defined for each transaction and supported by the applicable agreements.

## 2. Operating principles

1. Evidence before representation: no product, stock, supplier capability, buyer demand, quotation, route or delivery date is described as verified without dated supporting evidence.
2. Deal-level control: country-level information belongs in the general geography directory. A restriction arising in one transaction applies to that transaction and must not silently become a global country exclusion.
3. Segregation of duties: onboarding, commercial negotiation, compliance review, approval and payment authorization should not be treated as one interchangeable role.
4. Least privilege: confidential counterparty and transaction information is accessible only to authorized roles with a recorded business need.
5. Traceability: material changes to a product, counterparty, quotation, route, document or deal status are recorded with actor, timestamp, source and reason.
6. No implied execution: a website inquiry, indicative quotation or preliminary discussion is not an order, contract or commitment to supply.
7. Legal review: trade, sanctions, export-control, customs, tax and payment requirements are assessed for the specific parties, goods, end use, route and jurisdictions.

## 3. Proposed workstreams

| Workstream | Scope | Primary output |
|---|---|---|
| Commercial origination | Buyer/supplier inquiries, market needs, initial qualification | Structured opportunity record |
| Product intelligence | Product identity, specification, quality, origin and availability evidence | Product record and evidence pack |
| Counterparty onboarding | Legal identity, authority, ownership and role checks | Counterparty dossier and review status |
| Trade structuring | Price basis, quantity, delivery, payment and contractual allocation | Deal term sheet / negotiation record |
| Logistics coordination | Route options, terminals, transport, storage and schedule | Dated logistics plan and quotations |
| Compliance and risk | Sanctions, export controls, end-use, banking and route checks | Deal-specific review and decision log |
| Finance and economics | Landed-cost model, currency exposure, cash flow and sensitivity | Versioned deal calculation |
| Execution control | Contract milestones, documents, dispatch, acceptance and claims | Deal status and completion record |

The assignment of accountable persons and approval thresholds remains to be formally established.

## 4. Core registers

### 4.1 Product Register

Minimum fields:
- stable product ID and category;
- standardized product name and variant;
- specification version and measurement units;
- applicable standard and tolerances;
- origin and harvest/production period where relevant;
- packaging and storage requirements;
- minimum/maximum lot size where evidenced;
- supplier link and evidence references;
- availability status, source and verification date;
- publication eligibility and reviewer.

Product status vocabulary:
- DRAFT — incomplete working record;
- EVIDENCE_PENDING — evidence requested but not validated;
- UNDER_REVIEW — assigned for validation;
- VERIFIED_FOR_INTERNAL_USE — evidence reviewed for internal matching;
- PUBLIC_SUMMARY_APPROVED — only a non-confidential summary approved for public display;
- SUSPENDED — record temporarily blocked pending clarification;
- ARCHIVED — inactive historical record.

A status must not imply stock ownership or guaranteed availability.

### 4.2 Counterparty Register

Minimum fields:
- stable counterparty ID;
- legal name, jurisdiction and registration number;
- legal form and registered address;
- official website and independently verified contact channel;
- representative and evidence of authority;
- ownership/beneficial ownership information where lawful and required;
- commercial role (producer, exporter, importer, processor, logistics provider, agent, other);
- screening sources, date, reviewer and outcome;
- risk flags, unresolved questions and review expiry;
- access classification and retention basis.

Counterparty status vocabulary:
- LEAD;
- IDENTITY_PENDING;
- UNDER_DUE_DILIGENCE;
- APPROVED_FOR_DEFINED_SCOPE;
- RESTRICTED;
- REJECTED;
- DORMANT;
- ARCHIVED.

Approval is scoped to the role, transaction and review date. It is not a blanket endorsement.

### 4.3 Trade Request Register

Minimum fields:
- stable request ID and creation timestamp;
- request origin and authorized contact;
- buyer/seller role and counterparty references;
- product, specification and acceptable tolerances;
- quantity, unit, delivery window and frequency;
- origin, destination and delivery point;
- requested Incoterms® rule and named place;
- target price or pricing method, currency and validity;
- payment preference and documentary requirements;
- intended end use and end user where applicable;
- source documents and verification state;
- assigned owner, next action and due date;
- linked deal ID and decision history.

Request status vocabulary:
- RECEIVED;
- INCOMPLETE;
- QUALIFICATION;
- MATCHING;
- OFFER_REQUESTED;
- COMMERCIAL_REVIEW;
- COMPLIANCE_HOLD;
- APPROVED_TO_NEGOTIATE;
- DECLINED;
- CLOSED;
- CONVERTED_TO_DEAL.

No status should be presented as a confirmed purchase or sale unless the underlying legal and commercial event has occurred.

## 5. Deal lifecycle and gates

| Gate | Required evidence | Exit condition |
|---|---|---|
| G0 — Intake | Structured request, contact and role | Request is complete enough to assess |
| G1 — Identity | Legal identity, authority, ownership where required | Parties can be identified |
| G2 — Product | Specification, origin, availability and quality evidence | Product is sufficiently defined |
| G3 — Commercial | Price basis, quantity, delivery, payment and cost assumptions | Feasible terms for negotiation |
| G4 — Compliance | Deal-specific sanctions/export-control/end-use/banking/route review | No unresolved prohibition; required approvals documented |
| G5 — Contract | Draft and final agreements, signatory authority, conditions precedent | Authorized execution |
| G6 — Pre-shipment | Permits, transport, insurance, inspection and shipment documents as applicable | Shipment may proceed |
| G7 — Delivery and settlement | Transport evidence, acceptance, claims and payment records | Obligations reconciled |
| G8 — Closeout | Final economics, exceptions, lessons and retention | File closed and archived |

A failed or unresolved gate stops progression. Commercial urgency does not override a legal prohibition or missing mandatory evidence.

## 6. Geography and transaction-specific restrictions

The general geography directory is an information reference and may contain countries and territories regardless of whether a particular transaction is feasible.

Restrictions must be represented at the narrowest accurate scope:
- country or territory reference;
- specific party or beneficial owner;
- product / HS classification;
- end user and end use;
- route, transit jurisdiction or port;
- bank, insurer, carrier, vessel or other service provider;
- applicable sanctions or export-control regime;
- individual deal ID and review timestamp.

A restriction in one deal must not delete or globally disable a country in the master directory. The system should support deal-level holds, prohibited-party matches, route restrictions and jurisdiction-specific review outcomes. Any broader country policy requires a separate documented approval and legal basis.

## 7. Evidence and document control

Every evidence item should record:
- document ID and type;
- issuing organization and source channel;
- related product, counterparty or deal;
- issue date, expiry date and received date;
- original file location and cryptographic checksum where supported;
- verification method and reviewer;
- version, superseded status and confidentiality class;
- open questions and limitations.

A file received from a counterparty is not automatically verified. Verification may require issuer confirmation, independent registry checks, laboratory confirmation or professional review depending on the document.

## 8. Deal economics

The deal model should separate:
- source quotation and its validity;
- product price and currency;
- inland transport, storage, handling and loading;
- terminal, port and freight costs;
- insurance and inspection;
- customs, duties, taxes and levies where applicable;
- financing, payment fees and working-capital timing;
- FX assumptions and hedging costs;
- commissions and operating expenses;
- quality/quantity tolerances, claims and contingency;
- gross contribution, net contribution and sensitivity cases.

Each input must carry a source, timestamp, currency, unit and confidence/status label. Indicative values must never be silently promoted to confirmed values.

## 9. Access and information classification

| Class | Examples | Handling |
|---|---|---|
| Public | Concept, approved category descriptions, official contact route | May appear on website after editorial approval |
| Internal | Work instructions, aggregate pipeline metrics, non-sensitive workflow status | Staff access by role |
| Confidential | Quotes, counterparty dossiers, negotiation notes, supplier documents | Restricted access; logged viewing/export |
| Highly restricted | Banking data, identity documents, beneficial ownership records, screening details, credentials | Strong access controls, encryption, explicit authorization and retention review |

No confidential or highly restricted data may be placed in static public files, client-side JavaScript, public JSON registries, source control or public analytics payloads.

## 10. Proposed roles and separation of duties

- Commercial Lead — owns opportunity qualification and commercial coordination.
- Product & Supplier Analyst — validates product specifications and supplier evidence.
- Counterparty Due Diligence Reviewer — reviews identity, authority and ownership evidence.
- Compliance Reviewer — performs deal-specific legal/sanctions/export-control screening.
- Logistics Coordinator — obtains and validates route and transport information.
- Finance Analyst — builds and reviews deal economics and payment assumptions.
- Authorized Approver — records approval within a formally defined delegation of authority.
- System Administrator — manages access and security; does not approve commercial transactions solely by virtue of technical access.

These are proposed functional roles, not appointments or evidence that a staffed team currently exists.

## 11. Website and system boundary

The public page is an informational interface and inquiry channel. Until the protected backend is designed, implemented, security-tested and formally accepted:
- do not claim live inventory, verified offers, active partner accounts or transaction execution;
- do not publish private registers or counterparty information;
- do not collect sensitive identity or banking documents through an unapproved public form;
- route initial inquiries through the existing official reception channel;
- identify the commercial direction as being formed.

The future backend requires authentication, MFA, server-side RBAC, deal-level authorization, audit logging, secure document storage, encryption, backup/restore tests, retention rules, incident response and independent security review before go-live.

## 12. Operating KPIs — definitions before targets

Initial internal monitoring should define:
- qualified requests received;
- percentage of requests with complete specifications;
- time from intake to first substantive response;
- percentage of counterparties with current due-diligence review;
- percentage of product records with current evidence;
- percentage of deals passing each gate on first review;
- time spent in compliance hold and reason categories;
- quotation-to-negotiation conversion;
- completed deals and repeat counterparties;
- forecast-versus-actual logistics and landed cost;
- claims, delivery deviations and unresolved exceptions.

Targets must be set only after sufficient baseline data exists. No performance figures should be published without a defined period, denominator and evidence source.

## 13. Immediate implementation sequence

1. Reconcile this handbook with ITG-REG-001 and the Control Center MVP acceptance specification.
2. Finalize controlled vocabularies and required-field rules for the three registers.
3. Confirm role definitions, approval authority and access matrix.
4. Define the evidence/document taxonomy and retention rules.
5. Validate deal-level geography controls against test cases, including a case where one transaction is restricted but the country remains available in the master directory.
6. Complete the protected backend threat model and security design.
7. Build and test the internal prototype using synthetic data only.
8. Complete acceptance, security and operational readiness reviews before any live data or go-live decision.

## 14. Governance note

This document is a working design proposal. It does not constitute legal advice, a compliance clearance, an approved policy, a delegation of authority, an operating license or evidence of deployed capabilities. Any production process requires formal review, approval, resourcing and implementation evidence.
