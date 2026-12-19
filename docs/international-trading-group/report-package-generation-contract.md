# ITG Report Package Generation & Evidence-Binding Contract

**Document ID:** ITG-REPORT-GEN-001  
**Version:** 0.1 · 18 December 2026  
**Status:** WORKING DESIGN — NOT APPROVED — NOT IMPLEMENTED  
**Scope:** INTERNATIONAL TRADING GROUP / Trade Control Center  
**Parent standards:** ITG-REPORT-001; ITG-DATA-001; ITG-DEAL-REPORT-MAP-001

> This contract defines the controls required to produce a PDF Analytical Report and a separate ZHAKIN TEAM Written Conclusion from one frozen transaction snapshot. It does not establish a live report service, database, evidence vault, PDF renderer, approval authority or permission to process live transaction data.

## 1. Objective and non-negotiable invariant

One issued document package represents exactly one:

- `deal_id`;
- immutable `deal_version_id` and `deal_version_no`;
- server-calculated `snapshot_hash`;
- evidence cut-off timestamp and immutable evidence-set manifest;
- set of gate-decision IDs and their policy/version references;
- report standard version plus separate analytical-report and written-conclusion template versions.

The PDF Analytical Report and the separate ZHAKIN TEAM Written Conclusion MUST share the same package ID, Deal ID, Deal Version ID, snapshot hash, evidence-set hash, evidence cut-off, report standard version and package revision.

A mismatch blocks issue. The renderer must not combine the latest deal fields with older evidence or decisions. No browser-supplied value is authoritative for the frozen snapshot, evidence status, gate status, approval or output hash.

## 2. Logical package model

The package is a logical immutable aggregate. It does not replace the canonical Deal, DealVersion, Evidence, GateDecision, Approval, AnalyticalReport or Conclusion records.

| Object | Required identity / binding | Rule |
|---|---|---|
| ReportPackage | package_id, package_revision | Stable package identity; each regeneration creates a new revision |
| PackageManifest | manifest_hash, created_at, created_by | Canonical manifest; server-generated |
| DealBinding | deal_id, deal_version_id, deal_version_no, snapshot_hash | Exact immutable DealVersion |
| EvidenceSnapshot | evidence_cutoff_at, evidence_set_hash, evidence_refs[] | Frozen list of evidence IDs and exact versions/statuses |
| GateSnapshot | gate_decision_refs[], gate_policy_refs[] | Decisions bound to the same DealVersion |
| ReportArtifact | report_id, artifact_type=ANALYTICAL_REPORT, analytical_template_version, content_hash, storage_ref | Separate PDF artifact |
| ConclusionArtifact | conclusion_id, artifact_type=ZHAKIN_TEAM_CONCLUSION, conclusion_template_version, content_hash, storage_ref | Separate PDF artifact |
| PackageQA | structural, traceability, consistency, render, security, reviewer checks | All required checks must pass before FINAL |
| IssueEvent | issued_at, issuer, approval_ref, package_revision | Append-only issue record |

The package may be DRAFT, READY_FOR_REVIEW, APPROVED_FOR_ISSUE, FINAL, SUPERSEDED or WITHDRAWN. These are package lifecycle states, not deal-gate decisions.

## 3. Manifest contract

The server-generated manifest MUST contain, at minimum:

```json
{
  "schema_version": "ITG-REPORT-PACKAGE-MANIFEST/1.0",
  "package_id": "pkg_test_opaque",
  "package_revision": 1,
  "package_status": "DRAFT",
  "manifest_hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000",
  "created_at": "2026-12-18T12:00:00Z",
  "created_by": "synthetic_test_actor",
  "deal_binding": {
    "deal_id": "deal_test_opaque",
    "deal_version_id": "version_test_opaque",
    "deal_version_no": 1,
    "snapshot_hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000"
  },
  "evidence_binding": {
    "evidence_cutoff_at": "2026-12-18T12:00:00Z",
    "evidence_set_hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000",
    "evidence_refs": [
      {
        "evidence_id": "evidence_test_opaque",
        "evidence_version": 1,
        "status_at_cutoff": "VERIFIED",
        "content_hash": "sha256:0000000000000000000000000000000000000000000000000000000000000000"
      }
    ]
  },
  "gate_binding": {
    "gate_decision_refs": [
      "gate_test_opaque"
    ],
    "gate_policy_refs": [
      "policy_test_v1"
    ]
  },
  "standard_version": "ITG-REPORT-001/0.3",
  "template_versions": {
    "analytical_report": "itg-analytical-report-template/1.0",
    "written_conclusion": "itg-written-conclusion-template/1.0"
  },
  "artifacts": [
    {
      "artifact_id": "report_test_opaque",
      "artifact_type": "ANALYTICAL_REPORT",
      "template_version": "itg-analytical-report-template/1.0",
      "content_hash": "sha256:1111111111111111111111111111111111111111111111111111111111111111",
      "storage_ref": "test://synthetic/report.pdf"
    },
    {
      "artifact_id": "conclusion_test_opaque",
      "artifact_type": "ZHAKIN_TEAM_CONCLUSION",
      "template_version": "itg-written-conclusion-template/1.0",
      "content_hash": "sha256:1111111111111111111111111111111111111111111111111111111111111111",
      "storage_ref": "test://synthetic/conclusion.pdf"
    }
  ],
  "qa": {
    "structural": "NOT_RUN",
    "traceability": "NOT_RUN",
    "cross_document_consistency": "NOT_RUN",
    "render_review": "NOT_RUN",
    "security_review": "NOT_RUN",
    "human_review": "NOT_RUN"
  }
}
```

All IDs and hashes above are synthetic examples. Production identifiers, hash serialization and schema versions must be formally specified before implementation.

### 3.1 Canonicalization and hashing

- Hash the canonical server-side DealVersion snapshot, not a client payload.
- Freeze the evidence manifest as ordered tuples of evidence ID, evidence version, status-at-cutoff, scope, relevant dates and content hash (or approved immutable storage version).
- Exclude mutable display labels, transient URLs and secrets from the canonical hash input.
- Define deterministic UTF-8 serialization, key ordering, Unicode normalization, timestamp format, numeric representation and null handling before implementation.
- Use a cryptographic digest such as SHA-256 only after the canonical serialization rules are approved.
- Reordering an equivalent list must not change the hash if the schema defines that list as set-like; order-sensitive route and payment sequences must retain order.
- A hash proves byte-level identity of the canonical input; it does not prove that a source is true, authentic or legally sufficient.

## 4. Evidence freeze and traceability

At package creation, the service records an evidence cut-off and resolves the exact evidence versions available at that time. Later uploads, corrections, verification changes, expiry or revocation do not silently alter an existing package.

For every material factual assertion, the report content model must retain one or more evidence references or an explicit label from ITG-REPORT-001. The traceability index must map:

`claim_id → report_section → evidence_id/version → verification_scope → reviewer → observed_at`

Rules:

1. RECEIVED is not VERIFIED.
2. Evidence verified for one subject, assertion or date cannot be reused as broader verification.
3. EXPIRED, REJECTED, SUPERSEDED, CONFLICTING or out-of-scope evidence cannot support a positive finding without a clearly recorded limitation and fresh assessment.
4. Missing evidence remains NOT PROVIDED or NOT CHECKED; it is never converted to a zero-risk or positive value.
5. Evidence added after the cut-off requires a new package revision and a recorded impact assessment.
6. Confidential source files remain in approved restricted storage. The package stores opaque references and permitted metadata, not embedded KYC/UBO or banking source documents.

## 5. Gate and approval prerequisites

The report may be drafted while gates remain open, but its status and limitations must be explicit. FINAL issue is blocked when any mandatory gate is NOT ASSESSED, HOLD or FAIL, unless a formally approved policy explicitly permits an analytical report to be issued as a HOLD/DECLINE assessment and the document clearly states that it is not clearance to proceed.

The following are distinct and must not be conflated:

- gate status: NOT ASSESSED / PASS / HOLD / FAIL;
- gate conditions: zero or more named conditions, owners and due dates;
- overall analytical conclusion: CONTINUE / HOLD / DECLINE;
- formal transaction approval: PENDING / APPROVED / APPROVED_WITH_CONDITIONS / REJECTED / EXPIRED / SUPERSEDED;
- package lifecycle: DRAFT / READY_FOR_REVIEW / APPROVED_FOR_ISSUE / FINAL / SUPERSEDED / WITHDRAWN.

A report recommendation of CONTINUE cannot override a mandatory gate HOLD/FAIL or create transaction approval. The separate ZHAKIN TEAM conclusion must use the same gate snapshot and disclose unresolved conditions.

A geography PASS is only a geography-gate result. It does not substitute for party screening, AML/KYC, export controls, customs, product controls, banking confirmation or legal review.

Any geographic restriction included in the package must be sourced from the authoritative restriction record for the exact immutable DealVersion. It must not mutate the shared geography registry or create a global country exclusion. In particular, an exclusion recorded for Iran in one transaction cannot be generalized to other deals; absent an exclusion in the current DealVersion, the ordinary deal-specific policy and all independent legal/compliance checks apply.

## 6. Two-artifact output contract

A package contains two separate, independently identifiable PDF artifacts:

### A. PDF Analytical Report

- Full mandatory section structure from ITG-REPORT-001.
- Report ID, package ID/revision, Deal ID/version, snapshot hash, evidence cut-off and standard version and both artifact-specific template versions.
- Evidence labels and traceability references throughout.
- Explicit scope, assumptions, missing evidence, conflicts, risk register, open items and limitations.
- Confidentiality classification and controlled distribution metadata.

### B. ZHAKIN TEAM Written Conclusion

- Separate Conclusion ID and PDF artifact.
- Same package ID/revision, Deal ID/version, snapshot hash, evidence-set hash and cut-off as the analytical report.
- Concise findings, material risks, gate summary, CONTINUE/HOLD/DECLINE status, conditions, owners, deadlines, specialist referrals and validity limits.
- No claim of legal, regulatory, banking or transaction clearance unless a separately authorized source explicitly supports that statement.

The package manifest binds both artifact hashes. Replacing either PDF creates a new package revision; an issued artifact is never overwritten in place.

## 7. Generation lifecycle and idempotency

Proposed lifecycle:

1. CREATE_DRAFT — authorize user and exact deal/version.
2. FREEZE_INPUTS — load immutable snapshot, evidence versions and gate decisions server-side.
3. VALIDATE_BINDINGS — reject stale/mismatched IDs, hashes, policy versions or evidence.
4. BUILD_CONTENT — render report and conclusion from the same frozen package model.
5. GENERATE_PDFS — produce two separate PDF files using approved template/renderer versions.
6. RUN_AUTOMATED_QA — validate structure, required fields, references, cross-document bindings and metadata.
7. RENDER_REVIEW — inspect actual rendered pages, pagination, tables, fonts, links and clipping.
8. HUMAN_REVIEW — authorized reviewer checks evidence, analysis, consistency and confidentiality.
9. APPROVE_FOR_ISSUE — authorized approver records decision and authority reference.
10. ISSUE_FINAL — atomically bind artifact hashes and issue event to the package revision.
11. SUPERSEDE/WITHDRAW — append a lifecycle event; preserve the audit history and mark prior copies accordingly.

Idempotency rules:

- Same idempotency key and same canonical request returns the same draft package resource.
- Same key with a different canonical payload returns 409 IDEMPOTENCY_CONFLICT.
- A failed or interrupted render may be retried without duplicating an issued package.
- A new evidence cut-off, DealVersion, either artifact template version or substantive content change requires a new package revision.
- An issued package cannot be mutated; corrections create a superseding package with a reason and relationship to the prior revision.

## 8. Failure and fail-closed behavior

| Condition | Required result |
|---|---|
| DealVersion missing, mutable or hash mismatch | Block generation; no FINAL |
| Evidence reference missing or version mismatch | HOLD package; identify missing reference |
| Gate decision stale or bound to another version | HOLD package; require reassessment |
| Required source unavailable | Preserve explicit NOT CHECKED / HOLD; no inferred PASS |
| Report and conclusion binding mismatch | Block issue |
| Artifact hash missing or changed after QA | Invalidate QA; regenerate and repeat checks |
| PDF render clipping, broken pagination or unreadable content | Render QA FAIL; block FINAL |
| Confidential data appears in public artifact or metadata | Security QA FAIL; contain and investigate |
| Reviewer/approver authority missing | Block approval/issue |
| Renderer or storage service unavailable | Operational error; no clearance and no FINAL |

HTTP success, a completed render job or a generated file is not evidence of report correctness or approval.

## 9. Minimum API surface (proposal only)

Internal authenticated endpoints, unavailable to public clients:

- `POST /internal/v1/deals/{deal_id}/versions/{deal_version_id}/report-packages` — create draft package and freeze inputs.
- `GET /internal/v1/report-packages/{package_id}` — read authorized package manifest/status.
- `POST /internal/v1/report-packages/{package_id}/revisions` — create a new revision after explicit change reason.
- `POST /internal/v1/report-packages/{package_id}/generate` — generate both PDF artifacts from the frozen manifest.
- `POST /internal/v1/report-packages/{package_id}/qa` — run automated QA; human/render review remains separate.
- `POST /internal/v1/report-packages/{package_id}/approve` — record authorized approval with authority reference.
- `POST /internal/v1/report-packages/{package_id}/issue` — issue only when all required gates and QA checks satisfy the approved policy.
- `POST /internal/v1/report-packages/{package_id}/withdraw` — withdraw with reason; preserve audit history.

All reads and writes require server-side actor, role, deal-scope and package-scope authorization. Artifact download uses short-lived authorized retrieval, not public URLs. This API is a design proposal; no endpoint is implemented.

## 10. Security, retention and audit

- Store PDFs and source evidence in approved private object storage with encryption, malware scanning, MIME/signature validation and access logging.
- Never store confidential deal documents, credentials, personal data or bank details in Git, public site assets, public JSON or client-side storage.
- Keep immutable audit events for package creation, evidence freeze, generation, QA, review, approval, issue, supersession, download and withdrawal.
- Audit records contain identifiers, hashes, actor/action/time and reason; do not copy raw source files or secrets into audit logs.
- Apply approved retention, legal hold, data residency, deletion and backup/restore policies.
- Use least-privilege service identities and short-lived signed artifact retrieval links.
- Separate report author, reviewer and approver where the approved governance model requires segregation of duties.

## 11. Acceptance criteria before implementation or issue

### Design acceptance
- [ ] Canonical DealVersion snapshot and hash rules approved.
- [ ] Evidence versioning, status-at-cut-off and evidence-set hash rules approved.
- [ ] Report and conclusion content schemas approved.
- [ ] Package lifecycle, role matrix and segregation of duties approved.
- [ ] API, private storage, retention, audit and access model approved.

### Automated implementation acceptance
- [ ] Exact deal/version/snapshot binding enforced server-side.
- [ ] Evidence manifest is immutable for a package revision.
- [ ] Every material claim has a traceability reference or explicit evidence label.
- [ ] Report and conclusion share identical binding fields.
- [ ] Stale gate, evidence or policy references block FINAL.
- [ ] Idempotency and concurrency tests pass.
- [ ] Artifact hashes and issue event are atomically recorded.
- [ ] Unauthorized cross-deal reads and downloads are denied.
- [ ] Public output contains no restricted data.

### Output acceptance
- [ ] Both PDFs open and render correctly.
- [ ] A4 pagination, page breaks, tables, fonts, links and metadata are visually checked.
- [ ] No clipped, missing, duplicated or unreadable content.
- [ ] Report and conclusion agree on recommendation, conditions and evidence cut-off.
- [ ] Reviewer and approver identities/authority are confirmed.
- [ ] FINAL status is applied only after all mandatory checks.

## 12. Current implementation boundary

The contract remains a design artifact for the operational service/API, database, protected evidence vault, immutable manifest store, approval workflow and production issue service. The repository now contains a local/CI draft PDF generator described in Section 14. It is not a production service and does not access live deal data or protected storage.

The generator creates two separate draft PDFs from a caller-supplied frozen manifest and template-version-specific content payload. It validates the manifest, pins supported template versions, escapes content as plain text, enforces shared deal/package/evidence bindings, computes PDF SHA-256 hashes, writes a generated manifest, verifies extractable bindings and A4 page dimensions, and refuses to overwrite an existing output directory. It does not approve or issue a package. Actual visual inspection of pagination, clipping, tables, typography and confidentiality remains a human QA requirement.

**No production data, live transaction, public intake endpoint or external counterparty document is authorized by this design.**


## 13. Implemented contract validator (repository scope)

The repository now includes `scripts/itg_validate_report_package.py`, a command-line validator for the manifest contract. It validates the Draft 2020-12 schema and additional cross-field invariants:

- unique artifact IDs and unique evidence ID/version pairs;
- exactly one analytical report and one separate ZHAKIN TEAM conclusion;
- artifact template versions matching the package-level bindings;
- evidence cut-off not later than package creation time;
- opaque storage references without local absolute paths, embedded credentials or path traversal;
- fail-closed QA requirements: a package marked FINAL must have every mandatory QA status set to PASS.

Use `--require-final-ready` to require `APPROVED_FOR_ISSUE` and PASS for all mandatory QA checks. This is a readiness validation only: the tool does not approve, issue, render, store or mutate a package. It does not calculate or verify the cryptographic content hashes; it validates their declared schema format. Production canonicalization, trusted hash computation, protected storage, renderer, visual PDF inspection and authorized approval/issue services remain unimplemented.

Example:

```bash
python scripts/itg_validate_report_package.py path/to/manifest.json
python scripts/itg_validate_report_package.py path/to/manifest.json --require-final-ready
```


## 14. Implemented local/CI draft PDF generator

Repository entry point: `scripts/itg_generate_report_package.py`.

### Dependencies

Install the pinned-range dependencies from the repository root:

```bash
python -m pip install -r requirements-itg-report-generator.txt
```

The PDF renderer uses WeasyPrint. Linux environments must also provide Pango/Harfbuzz and fonts; the dedicated GitHub Actions workflow installs the required system packages.

### Create a content payload scaffold

```bash
python scripts/itg_generate_report_package.py --scaffold /secure/work/itg-content.json
```

The scaffold is tied to the exact current template filenames and placeholder sequence. Manifest-derived identity fields are marked null and cannot be overridden by the payload. Other fields start as explicit `NOT PROVIDED`; replace them with approved plain-text content or keep the explicit missing-data label. The renderer HTML-escapes all supplied values. Do not put restricted personal, KYC/UBO or banking source data in a repository file.

### Generate a draft package

```bash
python scripts/itg_generate_report_package.py \
  --manifest /secure/work/package-manifest.json \
  --payload /secure/work/itg-content.json \
  --output-dir /secure/output/itg-package-rev1
```

The output directory must not already exist. A successful run writes:

- `analytical-report.pdf` — the full analytical report;
- `zhakin-team-conclusion.pdf` — the separate ZHAKIN TEAM conclusion;
- `package-manifest.json` — manifest with actual PDF SHA-256 values and output references;
- `generation-summary.json` — page counts, artifact hashes and explicit `release_issued: false`.

The generated manifest hash is SHA-256 over canonical UTF-8 JSON (sorted keys, compact separators, Unicode preserved, non-finite numbers rejected) with the `manifest_hash` property omitted from the hash input. PDF artifact hashes are SHA-256 over the exact generated PDF bytes. The source manifest and content payload are never modified. If generation fails, the partial output directory is removed; an existing directory is never overwritten.

### Fail-closed boundaries

- Only `DRAFT` and `READY_FOR_REVIEW` manifests can be rendered.
- The generator supports only `itg-analytical-report-template/1.0` and `itg-written-conclusion-template/1.0`; a different version blocks generation.
- The same package ID, Deal ID, Deal Version, snapshot hash, evidence-set hash and evidence cut-off are inserted from the manifest into both outputs.
- PDF page dimensions are checked against A4 and required binding text is extracted and verified.
- The tool does not verify the truth/authenticity of evidence, recalculate the DealVersion/evidence-set hashes, run sanctions/KYC, decide transaction gates, approve, issue, upload to protected storage or mutate the source manifest.
- Automated A4 dimension and text checks are not a substitute for visual page-by-page review on desktop and iPhone. Human render, security, traceability and approval gates remain outstanding.
- Never label these generated drafts FINAL solely because the command completed successfully.
