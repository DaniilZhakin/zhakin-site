# Trade Control Center — internal dashboard UI specification

**Version:** 0.1 · 12 December 2026  
**Status:** implementation specification; not a deployed application.  
**Scope:** internal, access-controlled operations interface for INTERNATIONAL TRADING GROUP.

## 1. Product boundary

The dashboard is an internal workflow and control surface. It is not a public trading board, offer marketplace, payment system, or automated compliance decision-maker. The public Жакин.рф page remains an informational project profile and must not expose operational records.

All prototype records must be synthetic and visibly marked TEST. No real buyer, supplier, contact, beneficial-owner, banking, contract, or shipment data may be placed in the public repository.

## 2. Visual system and brand card

The dashboard header must use the INTERNATIONAL TRADING GROUP brand panel supplied by the project owner: dark emerald background, globe motif, gold wheat element, and the exact group name.

Placement:
- Top-level identity card, above operational KPIs and modules.
- Preserve the original brand artwork and proportions; do not redraw, crop away the globe/wheat, or replace it with a generic icon.
- Use a responsive image container with `object-fit: contain`; never stretch the artwork.
- Provide meaningful alt text and a high-contrast text fallback if the asset cannot load.
- Palette: deep emerald/graphite surfaces, restrained gold accents, readable light text.
- Avoid national flags and decorative geopolitical map treatments.

**Asset gate:** the original image file must be present in the approved project asset store before implementation. A previously created design-board object is not proof that the source image is available to the application. Do not substitute an approximate image.

## 3. Dashboard information architecture

### Header
- Brand panel.
- Product title: Trade Control Center.
- Environment badge: TEST / STAGING / PRODUCTION.
- Current user, role, access scope, and sign-out.
- Global search limited to records the current user is authorized to see.

### Management overview
- Active pipeline count.
- Requests awaiting evidence.
- Open HOLD decisions.
- Expiring checks.
- Deals awaiting approval.
- Next actions by owner and due date.

Every KPI must link to a filtered view and display its data timestamp. Empty states must say that no verified records are available; never manufacture operational activity.

## 4. Ten operational control blocks

1. **Deal Pipeline** — Deal ID, stage, owner, version, ageing, next action.
2. **Buyer Verification** — legal identity, authority, UBO review status, demand evidence.
3. **Supplier Verification** — legal identity, authority, product availability, offer evidence.
4. **Product & Specification** — commodity, classification status, origin evidence, quality parameters.
5. **Market & Route** — eligible destination market, origin, transit, route feasibility and service providers.
6. **Compliance Control** — KYC/KYB, sanctions, export controls, end-use and legal-review gates.
7. **Banking & Funds** — payer/payee consistency, bank review, source-of-funds status and payment transparency.
8. **Deal Economics** — price basis, cost lines, FX source/date, margin, cash-flow and scenario completeness.
9. **Logistics & Execution** — milestones, inspection, transport documents, delivery and claims.
10. **Approvals & Audit Trail** — decision owners, approval conditions, immutable event history and version changes.

Each block shows only summary status and authorized metadata. Restricted source documents remain in a separate protected vault.

## 5. Status model and blocking logic

Use the shared status vocabulary: NOT_STARTED, IN_PROGRESS, PASS, HOLD, FAIL, EXPIRED.

- A mandatory HOLD, FAIL, EXPIRED, or NOT_STARTED gate blocks progression to approval.
- A positive financial margin never overrides a compliance or legal HOLD/FAIL.
- A material change to parties, beneficial ownership, product, origin, end-use, quantity, destination, route, bank, payer, insurer, price, or contractual role creates a new deal version and triggers re-review of affected gates.
- The dashboard must show who made a decision, when, against which deal version, on what evidence, and until what date it remains valid.
- No automated integration may independently grant a legal, sanctions, banking, or export-control PASS.

## 6. Geography and data fixtures

The selectable market catalogue and all geographic filters must use an approved allowlist. Country code `IR` is excluded from selectable destinations, route suggestions, map layers, filters, fixtures, and sample transactions. The exclusion must be enforced in the data/query layer as well as the interface; hiding a label in the UI is insufficient.

No country should be presented as an approved market merely because it appears in a catalogue. Market eligibility and transaction-level clearance are separate controls.

## 7. Responsive behaviour

- Desktop: brand identity and overview at the top; ten control blocks in a clear two-column or three-column grid.
- Tablet: two-column grid with no horizontal page overflow.
- iPhone: single-column cards, compact KPI rows, readable status labels, touch targets of practical size, no clipped tables, and horizontally scrollable data tables only where unavoidable.
- The brand image must remain fully visible and retain its aspect ratio at all breakpoints.
- Filters and actions must remain usable without hover.

## 8. Access and security requirements

- Internal authentication with MFA.
- Role- and deal-scoped access; least privilege.
- Separate PUBLIC, INTERNAL, CONFIDENTIAL, and RESTRICTED information classes.
- No secrets, real KYC files, bank statements, or personal data in Git or browser bundles.
- Audit sensitive views, exports, permission changes, approvals, and administrative actions.
- Development fixtures must be synthetic; production data must never be copied into development.
- Production deployment requires legal/privacy review, threat modelling, independent security testing, backup/restore validation, and written business/security/compliance sign-off.

## 9. Acceptance checklist

- [ ] Approved original brand asset is available and used without distortion.
- [ ] All ten operational blocks render and link to their authorized views.
- [ ] Country code IR is absent from selectable markets, route suggestions, filters, map layers, and test fixtures.
- [ ] Mandatory gate blocking is enforced server-side, not only by disabled buttons.
- [ ] Deal version changes invalidate affected prior approvals.
- [ ] Restricted data is not exposed in dashboard summaries or client-side payloads.
- [ ] iPhone layout has no horizontal page overflow or clipped primary actions.
- [ ] Empty, loading, error, expired, HOLD, and FAIL states are tested.
- [ ] Audit events are generated for approvals, permission changes, and sensitive exports.
- [ ] Security and operational go-live gates are approved before production use.

## 10. Dependencies before implementation

1. Obtain the original brand image as a file and store it in the approved asset location.
2. Approve the internal application owner, operator, hosting jurisdiction, and data controller/processor roles.
3. Confirm the technology stack, authentication provider, database, protected document vault, and audit-log design.
4. Approve the role matrix and data retention policy.
5. Build a clickable prototype with synthetic records, then run UX and security review before connecting real data.
