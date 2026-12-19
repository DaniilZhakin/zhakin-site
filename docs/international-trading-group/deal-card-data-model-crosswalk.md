# ITG Deal Card → Canonical Data Model Crosswalk

**Document ID:** ITG-DEAL-CARD-MAP-001  
**Version:** 0.1 · 18 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT IMPLEMENTED  
**Parent documents:** ITG-DATA-001; ITG-DEAL-REPORT-MAP-001; ITG-DEAL-CARD-001

## 1. Purpose

This crosswalk prevents the Full Trading Deal Card from becoming a parallel database. The card is a user-facing aggregation of canonical records already defined by ITG-DATA-001. It must resolve to canonical identifiers and preserve the boundaries between request, master data, immutable deal versions, evidence, decisions, approvals and report artifacts.

The card is not itself a new master entity. It is a version-bound workspace/read model assembled from canonical records.

## 2. Section-to-entity mapping

| Card section | Canonical entities | Binding and rule |
|---|---|---|
| A. Intake & mandate | TradeRequest, RequestParty, Evidence, AuditEvent | Request ID remains distinct from Deal ID; source and received timestamp are preserved. |
| B. Parties & roles | Counterparty, Contact, OwnershipLink, DealParty, Evidence | Party references resolve to Counterparty or a declared-party placeholder; role is deal-version scoped. |
| C. Product & specification | Product, ProductSpecification, Evidence | Product master is separate from specification version and deal-specific origin/quality evidence. |
| D. Commercial terms | SupplierOffer, BuyerDemand, DealVersion | Terms are captured in the immutable DealVersion snapshot; offer and demand remain source records. |
| E. Geography & route | Route, DealRestriction, Evidence | Route and restrictions bind to the exact DealVersion; shared geography reference data is not mutated. |
| F. Banking & payment | DealParty, Evidence, GateDecision, protected review references | Payer/payee roles bind to the version; sensitive bank documents remain in approved protected storage. |
| G. Supply & execution | Counterparty, Site, Capability, SupplierOffer, Shipment/Milestone, Evidence | Capacity and availability are assertions until evidence supports the defined scope. |
| H. Deal economics | FinancialModel, CostLine, FXRate, Scenario, Evidence | Each model version binds to DealVersion; inputs preserve unit, currency, source and observation date. |
| I. Evidence register | Evidence | Evidence ID/version, scope, classification, status and storage reference; RECEIVED is not VERIFIED. |
| J. Gates A–H | GateDecision, Evidence, AuditEvent | Each decision binds to one DealVersion and policy version; decisions are append-only. |
| K. Risks & open items | DealVersion, GateDecision, Evidence, AuditEvent | Risks and open items are version-bound work records; closure requires recorded evidence or authorized disposition. |
| L. Report hand-off | AnalyticalReport, Conclusion, report package manifest | Two distinct artifacts share one immutable package binding and evidence cut-off. |
| M. Decision & audit | Approval, GateDecision, AuditEvent | Analytical recommendation, gate decision, formal approval and lifecycle remain separate dimensions. |

## 3. Canonical identity rules

- `request_id` identifies TradeRequest; it is never reused as `deal_id`.
- `deal_id` identifies the stable case container.
- `deal_version_id` identifies one immutable snapshot; all material terms and gate decisions bind to it.
- `counterparty_ref` resolves to a canonical Counterparty ID when identified. `declared_party_ref` is a temporary opaque reference when identity is not yet established; it is not a verified legal entity.
- `product_id` and `specification_id` remain distinct; the card's product section must not collapse master product and specification version.
- Evidence IDs are references to canonical Evidence records and protected storage; the card must not contain raw confidential source files.
- Gate IDs A–H map to canonical GateDecision.gate_type values under a controlled vocabulary; no client-supplied status is authoritative.
- Report and conclusion IDs refer to separate canonical artifacts, bound through one ReportPackage manifest.

## 4. Schema coverage amendments

The first schema draft did not explicitly model all of the intake fields described in section A, nor did it represent all route/service-provider roles from section E. Version 0.2 therefore adds:

- a required `intake` object with source, request type, received date, completeness, owner and next action;
- explicit `created_by` provenance;
- party references that distinguish canonical counterparties from declared parties;
- production source as a product-level reference/description;
- carrier, terminal, vessel, insurer and service-provider references in the geography/route aggregate.

These are references and permitted metadata only; no personal or confidential evidence is embedded.

## 5. Gaps before implementation

1. **Controlled vocabularies:** formalize GateDecision.gate_type mapping for A–H, party roles, units, currencies, Incoterms® edition/rule and product/HS taxonomies.
2. **Route normalization:** replace free-text route strings with ordered RouteNode records and typed service-provider references before API implementation.
3. **Party identity resolution:** define when a declared party becomes a Counterparty and how unresolved names are retained without creating duplicate masters.
4. **Evidence versioning:** formalize evidence record version, content hash, verification scope and status-at-cutoff serialization.
5. **Economics model:** define cost-line grain, FX conversion provenance, tax/legal assumptions and scenario calculation rules.
6. **Risk/open-item entities:** decide whether these become first-class canonical entities or remain typed workflow records linked to DealVersion and AuditEvent.
7. **Package binding:** define canonical serialization and the exact relation between ReportPackage, AnalyticalReport and Conclusion.
8. **Access control:** approve field-level access classes and server-side authorization before any live data is collected.

## 6. Implementation gate

No physical database, migration, public form, live API or production workspace is authorized by this crosswalk. Before implementation, the data owner must approve the canonical entity map, controlled vocabularies, privacy/security model, API contract, retention rules, audit integrity and rollback plan. Prototype validation must use synthetic data only.

## 7. Acceptance criteria

- [ ] Every card section maps to existing canonical entities or an explicitly approved new entity.
- [ ] No duplicate master record is created by the card UI.
- [ ] Request, Deal and DealVersion remain distinct.
- [ ] Counterparty and Product master references are version-safe.
- [ ] Evidence, gates, financial models, approvals and reports bind to exact DealVersion.
- [ ] Geography restrictions remain deal/version scoped.
- [ ] Restricted source documents remain outside Git and public storage.
- [ ] Gaps are resolved before physical schema or production implementation.
