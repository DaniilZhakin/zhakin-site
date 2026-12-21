# ITG Control Center — Synthetic UX Prototype

**Document ID:** ITG-TCC-PROTOTYPE-001  
**Version:** 0.1 · 21 December 2026  
**Status:** IMPLEMENTED AS A STATIC SYNTHETIC UX PROTOTYPE — NOT A SECURE APPLICATION — NOT APPROVED FOR OPERATIONS  
**Prototype:** `/prototypes/itg-control-center/`

## 1. Purpose

Provide a navigable, mobile-responsive demonstration of the proposed INTERNATIONAL TRADE CONTROL CENTER. The prototype translates the approved working information architecture into a tangible interface for product-owner review before any protected backend is designed or deployed.

It is not the public INTERNATIONAL TRADING GROUP landing page and does not replace it.

## 2. Included screens

1. Overview and synthetic queue indicators.
2. Trade Requests register with text/status filters and local-only request creation.
3. Deals and immutable-version presentation.
4. Counterparty index.
5. Product and specification register.
6. Control gates with explicit HOLD / NOT ASSESSED examples.
7. Report package with two distinct artifact types.
8. Local demonstration event timeline.

## 3. Data and security boundary

- Every fixture uses TEST-prefixed identifiers and fictional entities.
- The page carries `noindex,nofollow,noarchive` metadata and an explicit SYNTHETIC DEMO label.
- No API, network request, cookie, browser storage, authentication, MFA, authorization, evidence vault, or persistence is implemented. The GitHub Pages deployment workflow explicitly skips this file during the site-wide assistant/widget injection step, preserving the prototype's isolated static boundary.
- A request created in the form exists only in JavaScript memory for the current tab and disappears on reload.
- No real counterparty, contact, registration number, UBO, bank, transaction, route, contract, shipment or source document may be entered.
- Demo statuses are not screening results, legal opinions, sanctions decisions, approvals or transaction clearances.
- The public page `/international-trading-group.html` remains informational and is not connected to this prototype.
- The original ITG brand artwork was not bundled or approximated; the prototype uses a restrained typographic identity until the approved source asset is available.

## 4. UX and accessibility

- Responsive sidebar navigation becomes a horizontally scrollable navigation strip on narrow screens.
- Tables remain within horizontal scroll containers.
- Native form labels, visible focus states, semantic sections, accessible dialog labels and live status messaging are provided.
- The palette follows the ITG deep-emerald / gold visual system.
- The interface does not imply that role labels or access scopes are enforced; they are explanatory demo labels only.

## 5. Automated static checks

Workflow `.github/workflows/itg-control-center-prototype.yml` runs the Python unittest suite when prototype or test files change.

The tests verify:
- explicit no-index and synthetic-demo markers;
- presence of all eight required views and navigation controls;
- TEST identifiers and local-only event markers;
- absence of browser persistence and network-capable APIs;
- no external assets and no duplicate HTML IDs;
- clear disclaimers that the prototype is not production or transaction clearance;
- existence of local-only request creation.

These checks are static source checks. They do not constitute browser, visual, accessibility, penetration, backend or production acceptance testing.

## 6. Next implementation gates

1. Product-owner review of navigation, wording and mobile layout.
2. Approved original ITG brand artwork supplied and integrated without distortion.
3. Legal operator, jurisdiction, data controller/processor roles and data-residency decisions.
4. Threat model, privacy assessment, role/permission matrix and separation-of-duties approval.
5. Selection of hosting, database, identity provider, MFA, private evidence storage and audit architecture.
6. Backend contract implementation with synthetic integration tests.
7. Independent security, privacy, legal and business sign-off before any real data or pilot.

Until all gates are approved, the prototype remains a static public demonstration using synthetic data only. It must not be used to conduct, approve, clear or manage a real transaction.
