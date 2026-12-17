# ITG Deal Intake → Control Workflow → Analytical Report — integration map

**Document ID:** ITG-DEAL-REPORT-MAP-001  
**Version:** 0.1 · 17 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT OPERATIONAL  
**Scope:** canonical hand-off between the primary request, deal lifecycle, evidence register, versioned deal record, control gates and ITG-REPORT-001.

## 1. Purpose

This document defines how a commercial enquiry becomes a reviewable deal record and, only after sufficient evidence has been gathered, an analytical report and separate ZHAKIN TEAM conclusion. It reconciles the existing Deal Intake Template, Deal Control Workflow, Register & Lifecycle Alignment, Control Center Data Model and ITG-REPORT-001.

It is a documentation contract. It does not create a live database, secure document vault, public submission endpoint, workflow automation, screening service, PDF-generation service or legal authority.

## 2. Canonical record boundaries

| Record | Purpose | Identity / relationship | Mutability |
|---|---|---|---|
| Trade Request | Initial buyer request, seller offer or partnership enquiry | Request ID; source channel; received timestamp | Append-only history; corrections as events |
| Counterparty | Legal entity master and verified attributes | Counterparty ID | Controlled updates with provenance |
| Product / Specification | Product definition and measurable specification | Product ID / Specification Version | Versioned |
| Deal | Commercial case container after qualification | Deal ID; linked Request ID | Lifecycle changes are audited |
| Deal Version | Immutable snapshot of material transaction terms | Deal Version ID; Deal ID; version number; snapshot hash | Immutable; new version for material changes |
| Evidence Item | Source document or independently captured evidence | Evidence ID; subject; version scope | Immutable record; status events appended |
| Gate Decision | Decision for one gate on one exact deal version | Decision ID; Deal Version ID; evidence references | Immutable decision history |
| Approval | Formal decision by authorized approver | Approval ID; exact version; conditions; expiry | Immutable |
| Analytical Report | Evidence-led assessment of one exact version | Report ID; Deal Version ID; standard version | Versioned deliverable |
| ZHAKIN TEAM Conclusion | Separate concise decision-oriented conclusion | Conclusion ID; Report ID; exact Deal Version ID | Versioned deliverable |

A request is not a deal. A deal is not an order or contract. A received document is not a verified fact. A counterparty review is not blanket approval. A report is not a legal opinion or regulatory clearance.

## 3. Canonical lifecycle and hand-off

| Stage | Input | Required output | Exit condition |
|---|---|---|---|
| 0 — Intake | Enquiry and source | Request ID, timestamp, owner, source, completeness gaps | Minimum information available for review |
| 1 — Completeness | Intake fields | Missing-information list and next action | Sufficient scope for identity/commercial review |
| 2 — Identity & authority | Public registry and authority evidence | Counterparty records, scoped identity/authority status | Parties and representation established or HOLD |
| 3 — Commercial qualification | Demand/offer, product and terms | Comparable request/offer profile; product specification | Request qualifies for conversion or is declined/on hold |
| 4 — Deal creation | Qualified request | Deal ID, Request link, Deal Version 1, snapshot | Versioned case record exists |
| 5 — Evidence & gates | Deal snapshot and source evidence | Evidence Register and A–H gate decisions | Mandatory gates individually assessed |
| 6 — Economics & legal | Validated inputs and quotations | Version-bound model, assumptions, legal questions/opinions | Model and legal structure reviewed |
| 7 — Analytical report | Evidence, decisions, model, open items | ITG-REPORT-001 report and separate conclusion | QA confirms traceability and limitations |
| 8 — Approval | Complete decision pack | Authorized, conditional, hold or decline decision | Written approval scoped to exact version |
| 9 — Execution / close | Approved contractual arrangement | Milestones, shipment, payments, acceptance, close-out | Completed or stopped with audit trail |

A stage transition must not be inferred from elapsed time, a filled field, a document upload or a commercial request to proceed.

## 4. Evidence contract

Every material statement in the analytical report must be traceable to one or more Evidence IDs or explicitly labelled as an assumption, preliminary input, missing item or unchecked matter. The report's evidence register is section 15; findings and discrepancies are section 16; open items are section 17; the separate ZHAKIN TEAM conclusion is section 18; sources and limitations are section 19.

Minimum Evidence Item metadata:

- Evidence ID, evidence type, subject type and subject ID;
- Deal ID and Deal Version ID when transaction-specific;
- issuer/source, acquisition method and source reference;
- received, observed, valid-from and valid-until dates where applicable;
- access classification: PUBLIC / INTERNAL / CONFIDENTIAL / RESTRICTED;
- integrity metadata / hash where supported by approved storage;
- reviewer, review timestamp, verification scope and outcome;
- supersedes / superseded-by relationship where applicable.

Canonical evidence statuses: RECEIVED, PENDING_REVIEW, VERIFIED, REJECTED, EXPIRED, SUPERSEDED.

Report evidence labels remain distinct: VERIFIED, PROVIDED / NOT INDEPENDENTLY VERIFIED, PRELIMINARY, ASSUMPTION, NOT PROVIDED, NOT CHECKED, CONFLICTING, EXPIRED / SUPERSEDED.

Do not translate RECEIVED into VERIFIED. A verification result applies only to the specific item, assertion, scope, reviewer and date. Expired, conflicting or superseded evidence cannot silently support a PASS.

## 5. Gate-to-report traceability

| Gate | Required review scope | Evidence / decision record | Report destinations |
|---|---|---|---|
| A — Intake | Source, completeness, mandate and scope | Request record; source evidence; intake decision | 0–2, 17, 19 |
| B — Counterparty | Legal entities, ownership, authority, intermediary chain | Counterparty and scoped review records | 3–5, 14–17 |
| C — Product | Specification, classification, origin, quality and availability | Product/specification and supply evidence | 6–7, 14–17 |
| D — Country & sanctions | Parties, origin, destination, transit, end user/end use, applicable regimes | Deal-version-bound screening/review evidence | 8, 14–17 |
| E — Route & services | Route, carriers, terminals, vessel where relevant, insurance and service providers | Route and service evidence | 8, 10, 14–17 |
| F — Banking & funds | Banks, payer, payee, payment path and source of funds | Protected banking/compliance review references | 9, 14–17 |
| G — Economics & legal | Price basis, cost stack, funding, FX, contracting role, legal terms | Version-bound financial model and legal review | 11–14, 16–17, 19 |
| H — Approval | Complete evidence pack, authority, conditions and expiry | Approval record | 14, 17–19 |

The report standard's section numbering is authoritative: 0 document control; 1 executive summary; 2 mandate/scope; 3 transaction profile; 4 counterparty identity; 5 authority; 6 product; 7 supply; 8 geography/route/compliance; 9 banking; 10 logistics; 11 contractual/legal; 12 market/pricing; 13 economics; 14 risk; 15 evidence; 16 findings; 17 open items; 18 separate ZHAKIN TEAM conclusion; 19 sources/assumptions/limitations; 20 appendices. The table above maps gate coverage to the sections most likely to carry its findings; the report's own mandatory structure remains controlling. If its numbering changes, update this crosswalk before changing downstream forms or software contracts.

## 6. Version invalidation and reassessment

A new Deal Version is required when a material attribute changes, including:

- buyer, seller, intermediary, UBO, control or representative authority;
- product, specification, HS/CN classification, quality or origin;
- quantity, unit, tolerance, price, currency, price basis or delivery window;
- destination, end user, end use, transit country or route;
- bank, payer, payee, payment path or source of funds;
- carrier, vessel, terminal, insurer or other material service provider;
- Incoterms® edition/rule/named place or contracting entity/role.

The new version preserves the prior snapshot and records change reason, actor, timestamp and affected checks. Prior approvals remain in the audit history but are not valid for the new version unless the responsible reviewer explicitly re-assesses and re-issues them. A stale or mismatched decision results in HOLD.

Geographic restrictions and screening outcomes are deal/version-scoped. They must never mutate the master country dictionary or create a global country exclusion from a single transaction.

## 7. Decision semantics

- PASS: required evidence has been reviewed for the exact scope and version; reviewer, date, conditions and expiry are recorded.
- HOLD: information is missing, ambiguous, stale or requires specialist review; no progression to binding commitments.
- FAIL: a confirmed prohibition, material misrepresentation or unmitigable critical issue exists.
- NOT ASSESSED: no decision has been made; it is not equivalent to PASS.

Critical FAIL cannot be offset by a score or unrelated PASS results. An overall report recommendation (CONTINUE, HOLD, DECLINE) is a separate synthesis and cannot override a gate owner's mandatory HOLD/FAIL.

## 8. Data protection and public/private boundary

Public website intake may collect only minimum non-sensitive business enquiry information and must display a clear notice that submission creates no offer, order, contract, clearance or obligation. Do not collect passports, bank account details, complete UBO files, confidential contracts or raw screening data through public forms.

The working evidence store must be separately approved, access-controlled, logged, retention-managed and appropriate to relevant jurisdictions. This repository contains only blank templates and design documentation. No real deal records or personal/commercially sensitive evidence belong here.

## 9. Report production quality assurance

Before issuing the report and separate conclusion, confirm:

1. Report ID, Deal ID, Deal Version ID and standard version are consistent.
2. Every material factual assertion has an Evidence ID or explicit evidence label.
3. Evidence source, date, scope, expiry and reviewer are visible where relevant.
4. All A–H gates have explicit statuses; NOT ASSESSED is not PASS.
5. Conflicts, missing documents, assumptions, limitations and open conditions are disclosed.
6. Financial inputs are comparable, dated, sourced and tied to the exact version.
7. Legal/compliance conclusions are attributed to qualified reviewers and are not invented by the report author.
8. The separate ZHAKIN TEAM conclusion matches the report and does not overstate certainty.
9. No confidential attachment or sensitive identifier is embedded in a public or repository-hosted report.
10. Any material change after report issue triggers impact review and, where necessary, a new report version.

## 10. Non-operational status and implementation prerequisites

This design is not a deployed system. Before implementation, the project owner must approve data ownership, legal basis and privacy notices, access roles, secure evidence storage, retention/deletion policy, audit requirements, identity/authentication, hosting, integrations, incident response, API contracts and operational responsibilities.

No public form should be connected to a production database until those controls have been designed, approved, implemented and tested.
