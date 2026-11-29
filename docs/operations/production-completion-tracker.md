# TMRDS Production Completion Tracker

**Project:** Tri-State Medical Research Discovery System (TMRDS) / Quantum Rubik's Cure Engine (QRCE)  
**Snapshot:** 2026-11-28  
**Scope:** This tracker applies only to `ATphobia22/TMRDS`. It does not track TSM or the River Valley game.

## Verified repository baseline

- Main commit at snapshot: `47739aa5f66c78b5f8a857aa365bebcf6c29bcad` (PR #85 squash merge).
- PR #84 service-authentication configuration hardening is merged as `acf1761281285d53dc6b32ea534e9bda2d0911cd`; the PR reported 13 successful checks.
- PR #85 API-key configuration fail-closed hardening is merged as `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; its exact head `450ca1e89a91c7be546ca3a1c962b6f642d93f09` reported 16/16 successful checks before merge.
- No open pull requests were returned immediately after PR #85 merged.
- Main's post-merge check run had 15 checks; several were still `in_progress` at this snapshot. Recheck the exact main SHA before release or another merge.
- GitHub reported repository admin/push capability for the user, but the connected integration's branch-protection read returned 403 and it exposes no branch-protection/ruleset write action. Do not infer that required protections are enabled.

## Release posture

**Infrastructure/software release:** conditional; only commit-specific passing checks count.  
**Clinical / patient-data deployment:** **NOT APPROVED**. Public and synthetic research only until independent intended-use, privacy/security, interoperability, clinical safety and institutional approvals are recorded. Passing CI is not clinical validation, HIPAA compliance, FDA clearance or deployment authorization.

## Completion workstream

| Workstream | State | Acceptance evidence / next action |
|---|---|---|
| Architecture and repository organization | Existing architecture is present; comprehensive audit incomplete | Inventory implemented modules and remove duplicate/stub paths with tests |
| Versioned data models and migrations | Partial / environment-dependent | Validate schema versions, migration ordering, rollback and disposable PostgreSQL/Neo4j tests |
| Authenticated API | **Recent P0 remediation merged** | Recheck main CI; audit every protected route and negative scope/tenant tests |
| Public biomedical adapters | Implemented in part | Source-by-source license/access review, rate limits, timeouts, freshness and citation tests |
| Evidence ledger and provenance | Implemented in part | Reproducible hash/signature, source lineage, immutable event and export-integrity tests |
| FHIR R4 / US Core / SMART OAuth2 PKCE | Not independently certified | Synthetic HAPI conformance, negative scope and tenant-isolation tests; no live write-back |
| OMOP / DICOM interoperability | Research components exist; integration evidence incomplete | Versioned mappings, de-identified/synthetic fixtures, conformance and round-trip tests |
| Classical CPU/GPU research | Available components; benchmark completeness unverified | Deterministic baselines, hardware/software manifests and reproducible performance reports |
| Quantum simulator / IBM / Braket | Adapter work exists; production validation unverified | Simulator equivalence tests; hardware disabled by default; no paid jobs without authorization |
| Workstation and offline runtime | Partial distribution surfaces exist | Clean install, offline dependency wheelhouse, checksum, startup and rollback tests |
| Security and privacy | P0 API-key/JWT fixes merged | Threat model, secret/log review, key rotation, retention/deletion, incident runbook and SBOM review |
| CI/CD and branch protection | Workflows exist; branch protection is an owner action | Owner configure PR/review/check rules, stale approval dismissal, resolved conversations, no force-push/delete |
| Monitoring and deployment | Runbook/metrics exist; alert receiver is placeholder | Verify staging probes, real alert routing, backup/restore and rollback drills |
| Signed distribution | Release verification workflow exists; signed published packages not verified | Build reproducibly, generate SBOM/provenance, sign and verify artifacts before publication |
| Durable completion reporting | This tracker | Update only with exact SHA, PR, workflow/test evidence, artifacts and blockers |


## Latest engineering run — 2026-11-28

- PR #86 tracker branch commit `533bb958dc28c0221a16c18b1bdec8100691be65`: six PR-triggered workflows were fetched and all six completed successfully (TMRDS CI, security/interoperability, CodeQL, supply-chain security, offline workstation integrations, and synthetic imaging). The review API returned no submitted reviews. PR #86 remains open; do not merge until review/protection requirements are established.
- PR #87: [least-privilege service read scope](https://github.com/ATphobia22/TMRDS/pull/87), branch `security/service-read-scope-20261128`, head `e2f9b48f5869e12fe0c33764f09d45e079a5e690`. It separates read (`evidence.read`) and write (`evidence.write`) service dependencies and applies read scope to the protected synthetic FHIR GET route. Regression tests were added for requested scopes and missing-read-scope denial.
- PR #87 CI was observed queued for all six workflows at this snapshot; combined commit status returned no status entries. No local test execution is claimed. PR #87 review API returned no reviews and the PR was not mergeable at creation.
- Main remains at `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; no main merge occurred in this run.

## Required owner action — issue #28

Configure main branch ruleset in GitHub settings. The current connector cannot read or write this administrative setting. Require pull requests, the exact stable CI/security/supply-chain/CodeQL checks, appropriate independent reviews, review of the latest push, resolved conversations, and block force-push/deletion. Verify a failing check actually prevents merge. Keep issue #28 open until this is demonstrated.

## Next bounded tasks

1. Recheck PR #87 workflows at exact head `e2f9b48f5869e12fe0c33764f09d45e079a5e690`; inspect failures, then request/obtain required review before merge.
2. Complete endpoint-by-endpoint authorization tests; retain intentional public research routes and verify write/clinical routes remain protected.
3. Recheck PR #86 current-head CI after this tracker update and obtain required review before merge.
4. Execute synthetic interoperability and disposable database migration/restore tests; publish reports, not unsupported compliance claims.
5. Validate offline installation and release artifact signing/verification; close clinical-promotion issue #27 only with independent evidence and qualified sign-offs.

## Safety and evidence rules

- Never upload PHI to external quantum or AI providers.
- No paid hardware jobs, paid infrastructure, credential changes, live EHR writes or public release publication without explicit authorization.
- Keep hardware submission disabled by default; label mocks and simulator output honestly.
- Never claim cure, clinical efficacy, quantum advantage, physical hardware execution, regulatory approval or HIPAA compliance without evidence.
- Record failures and unverified items as blockers; do not convert them to completed checkboxes.


## Latest engineering run — 2026-11-28 16:42 UTC

- Main remains at `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; combined commit status returned no status entries and no PR-triggered workflow runs were returned for this merge commit. This is not evidence that all post-merge checks ran or passed.
- PR #87 remains open on `security/service-read-scope-20261128`, latest head `70c28014ddb07c5838480a4c078d59faf2446bbb`. Earlier head `e2f9b48f5869e12fe0c33764f09d45e079a5e690` had six successful workflows. Six new workflows were created for the latest head (TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, QRCE Offline Workstation Real Integrations, Synthetic Imaging Tools); at last inspection they were queued/pending, so current-head validation remains open.
- PR #87 was extended with a route-audit correction: `scripts/audit_api_routes.py` now recognizes `require_service_read_identity` and emits `service_auth_scopes` metadata. Regression tests assert that the synthetic FHIR GET is classified as read-scoped and synthetic lab trend POST remains write-scoped. Commits: test `b3c0d8b2082c2e992f637f4cb6dfad15cad62adc`; implementation `70c28014ddb07c5838480a4c078d59faf2446bbb`.
- PR #87 has no submitted reviews as of this run. No merge was attempted. Its PR body now records the latest SHA and distinguishes earlier green workflow results from pending latest-head checks.
- PR #86 tracker branch had six successful workflows on head `b7ec55dd45c55d06a31d01135994693b2aad38e1`; no submitted reviews were returned. PR #86 remains open.

## Next bounded actions

1. Recheck all six workflows for PR #87 at exact head `70c28014ddb07c5838480a4c078d59faf2446bbb`; inspect and repair any failing job before requesting review.
2. Obtain independent review and establish required branch protection before merging PR #87 or documentation PR #86. The connected integration still cannot read/write repository rulesets; owner action in issue #28 remains outstanding.
3. Expand route-level authorization tests to cover all protected mutation/read routes, including synthetic imaging, public-record preview, evidence ingestion, and data-fabric sync. Preserve intentional public research routes.
4. Continue synthetic FHIR/OMOP/DICOM contract tests and disposable database migration/restore tests; keep results separate from standards certification.
5. Verify offline installation and signed artifact verification on clean supported hosts before considering distribution ready.


## Latest engineering run — 2026-11-28 16:46 UTC

- Repository default branch is `main`; the latest commit remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. No main-branch write or merge was performed.
- Open PR #86 (this tracker) and PR #87 (least-privilege service read scope) were confirmed by direct issue/PR fetches. Both have no submitted review records; no merge was attempted.
- PR #87 head advanced from `70c28014ddb07c5838480a4c078d59faf2446bbb` to `048eef7b1775b2af191da9810d49cd18d8e4f8d8`.
- CI at the previous PR #87 head `70c2801`: four of six workflows passed; TMRDS CI and Security/Interoperability failed. Full non-integration suite: 590 passed, 2 failed, 28 skipped, 16 deselected, 58 subtests passed. Both failures were the newly added route-audit tests not finding included medical workbench routes.
- Root cause: dependency lock resolves FastAPI 0.162.0, where `include_router()` stores lazy included-router tree nodes rather than flattening all APIRoutes into `app.routes`. The static route audit's flat `isinstance(route, APIRoute)` loop silently omitted nested endpoints.
- Corrective commit `048eef7b1775b2af191da9810d49cd18d8e4f8d8` updates `scripts/audit_api_routes.py` to use FastAPI's public `iter_route_contexts()` API and effective route contexts, with a fallback for older versions. PR #87 body records the failure evidence and correction.
- Six workflows were observed running on the exact new head `048eef7b1775b2af191da9810d49cd18d8e4f8d8`: TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, QRCE Offline Workstation Real Integrations, and Synthetic Imaging Tools. At the time of this tracker update they were still in progress. No local test run is claimed.
- The failed prior CI run uploaded artifact `tmrds-ci-test-results` (artifact ID `15271782122`, SHA-256 `65a662e9caa4d9e7b38ed8eaa27c8fe61ea66feae3d07c64d0da72c9675e76bd`); it documents the failing head only, not a passing result.
- PR #86 and #87 both still require independent review and confirmation of applicable branch-protection gates. Issue #28 remains the owner action for enabling required branch rules. Issue #27 remains the independent clinical/privacy/safety promotion gate.

## Next bounded actions

1. Recheck all six workflows on PR #87 exact head `048eef7b1775b2af191da9810d49cd18d8e4f8d8`; inspect logs if any fail.
2. If CI is green, request independent review; do not merge without current-head passing required checks and confirmed approval requirements.
3. Continue endpoint-by-endpoint runtime authorization tests after the declared-route inventory is corrected; specifically verify `evidence.read` cannot mutate and `evidence.write` remains required for protected mutations.
4. Audit synthetic imaging, public-record preview, evidence ingestion and synchronization endpoints without changing intended public research routes.
5. Continue synthetic FHIR/OMOP/DICOM contracts, migration/restore tests, offline installation and signed artifact verification. Keep clinical and release approvals distinct.


## Latest engineering run — 2026-11-28 16:47 UTC

- PR #87 route-inventory correction exposed an additional security gap after the first scanner fix. The prior flat scan had silently omitted nested FastAPI routes; once the public `iter_route_contexts()` iterator was used, the CI route audit identified five POST endpoints without a declared auth dependency:
  - `POST /api/v1/cube/structure/predict`
  - `POST /api/v1/cube/quantum/vqe`
  - `POST /api/v1/governance/ai/validate`
  - `POST /api/v1/evidence/semantic-search`
  - `POST /api/v1/interoperability/fhir/validate`
- These are research read/compute/validation operations, not evidence writes. To avoid treating POST as permission to accept arbitrary unauthenticated input, the PR now declares `require_service_read_identity` on all five. The FHIR validator can accept resource-shaped payloads, so the route is not left publicly callable merely because it validates rather than persists data.
- Test-first commit `19622a967fe3cd8608621a27304b83d338c559af` asserts all five endpoints are declared `evidence.read` routes. Implementation commits: `914da138a9baf4c7c89bdf674c6cb2a90034649a`, `79e1c719dfe4f3da6c0eda1a5692e4c4fd097645`, `2e92b35e33f4030bc7dca5a330e8f07105757e7f`, `df4571ac0d5cda6026f89a2f08b57fd99c946516`.
- PR #87 current head is `df4571ac0d5cda6026f89a2f08b57fd99c946516`. Six workflows were observed for this exact head: TMRDS CI in progress; Security/Interoperability queued; CodeQL pending; Supply Chain Security pending; QRCE Offline Workstation Real Integrations queued; Synthetic Imaging Tools queued. No result is yet green or failed on this head.
- The route inventory is static declared-dependency evidence only. Runtime service authentication remains conditional on production mode or `TMRDS_SERVICE_AUTH_REQUIRED=true`; validate the actual JWT scope behavior in the follow-on runtime tests.
- PR #87 still has no submitted review. PR #86 tracker PR still has no submitted review. No merge was attempted.

## Next bounded actions

1. Recheck all six workflows on exact PR #87 head `df4571ac0d5cda6026f89a2f08b57fd99c946516`.
2. Inspect route-audit artifact and confirm route count plus no unguarded writes; run full unit suite after audit stage passes.
3. Add/verify runtime negative tests for `evidence.read` vs `evidence.write` on the five routes; ensure no patient payload is sent to external providers.
4. Obtain independent review and owner-confirmed branch protection before any merge.
5. Continue synthetic FHIR/OMOP/DICOM and migration/restore validation, then offline distribution and signed-artifact tests.


## Latest engineering run — 2026-11-28 16:48 UTC

- PR #87 exact head `df4571ac0d5cda6026f89a2f08b57fd99c946516` now has these confirmed workflow results:
  - TMRDS CI: **success**. Route audit: 72 routes, zero duplicate method/path pairs, zero POST/PUT/PATCH/DELETE routes without a recognized declared auth dependency. Python compile, Docker Compose config, Docker image build, container liveness, focused IBM quantum tests, and full non-integration tests passed.
  - Full non-integration suite: **593 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
  - Security and Interoperability: **success**.
  - CodeQL: **success** for Python and GitHub Actions.
  - Supply Chain Security: **success** for dependency-change review and locked dependency audit.
  - Synthetic Imaging Tools: MONAI metrics, public documents, and synthetic imaging jobs succeeded; OHIF research build was still running at this snapshot.
  - QRCE Offline Workstation Real Integrations: local-policy contract succeeded; Windows binary packaging was still queued at this snapshot.
- PR #87 body updated with exact-head validation and remaining workflow states. PR #87 still has no submitted review; do not merge while OHIF/Windows jobs remain unfinished or independent review/branch-protection requirements are unconfirmed.
- PR #86 tracker updated to record the lazy-router inventory failure, the five additional unguarded POST routes, their read-scope hardening, and the current CI evidence. Its updated documentation commit is `5b1e405776c76a2775c1f9e5d9cbc33f10b5df0d`; PR checks for this latest tracker commit must be rechecked separately.
- No main-branch merge occurred. Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. No branch protection write/read capability is exposed by the connected GitHub toolset; issue #28 remains the owner action.

## Next bounded actions

1. Recheck the OHIF research build and Windows binary packaging workflows for exact PR #87 head `df4571ac0d5cda6026f89a2f08b57fd99c946516`.
2. If both pass, request independent review and confirm branch protection/approval gates before merge.
3. Recheck the latest PR #86 tracker commit workflows and obtain review.
4. Continue runtime scope denial tests and audit any further endpoints revealed by route inventory; preserve public GET research routes intentionally.
5. Move to synthetic FHIR/OMOP/DICOM conformance and database migration/restore testing only after this security PR is resolved.


## Latest engineering run — 2026-11-28 16:51 UTC

- PR #87 advanced to exact head `f9386dc78c14af6d324b141d07a21978deb134c2` (16 commits, 10 changed files). The service read-scope change now covers the synthetic FHIR GET route plus the five research/validation POST routes enumerated in the PR description. The deterministic route audit recognizes read scopes and expands FastAPI >=0.137 lazy included-router contexts through the public `iter_route_contexts()` API.
- FHIR validation now requires a `synthetic-*` fixture ID and exact `meta.tag` classification `urn:tmrds:data-classification=synthetic`. Response metadata explicitly states that the tag is an unverified caller attestation, that no persistence is enabled, and that no external transmission occurs. Regression tests cover accepted synthetic fixture, missing classification, and non-synthetic ID. This is not proof of de-identification; real patient data must not be submitted to this endpoint.
- Six fresh workflows were queued/pending on exact head `f9386dc78c14af6d324b141d07a21978deb134c2`: TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, Synthetic Imaging Tools, and QRCE Offline Workstation Real Integrations. Prior-head successes do not validate this latest FHIR boundary change.
- PR #87 has no submitted independent review. No merge attempted.
- PR #86 tracker branch head `5b1e405776c76a2775c1f9e5d9cbc33f10b5df0d` workflow snapshot: Supply Chain Security success; QRCE Offline Workstation Real Integrations success; Synthetic Imaging Tools in progress; TMRDS CI, Security/Interoperability, and CodeQL canceled after subsequent documentation pushes. PR #86 has no submitted review and remains open.
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. Issue #28 still records `main.protected=false` (last verified 2026-10-25); no ruleset administration is available through the connected GitHub integration. Owner must establish and verify required PR, review, and check enforcement before merge.

## Next bounded actions

1. Recheck all six workflows for exact PR #87 head `f9386dc78c14af6d324b141d07a21978deb134c2`; repair any failure before review.
2. Verify route-audit output contains all expected read/write scopes and zero unguarded state-changing routes.
3. Confirm FHIR synthetic marker tests pass and keep the response wording explicit that a marker is an unverified attestation, not de-identification.
4. Obtain independent review and owner-confirmed branch protection before merging either open PR.
5. After this security gate, continue synthetic FHIR/OMOP/DICOM contract and migration/restore tests, then clean-host offline install and signed-artifact verification.


## Latest engineering run — 2026-11-28 17:43 UTC

- Repository `main` remains at `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. The open PRs are #86 (this tracker) and #87 (service read/write scope hardening). No main-branch write or merge occurred.
- PR #87 exact head `f9386dc78c14af6d324b141d07a21978deb134c2` completed all six required project workflows successfully: TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, Synthetic Imaging Tools, and QRCE Offline Workstation Real Integrations. The six corresponding run IDs were `46167297614`, `46167297649`, `46167297611`, `46167297635`, `46167297669`, and `46167297622`. This validates that exact head only.
- Added route-level authorization integration tests on PR #87 in commit `775a34ba03659500fb2f9b14bfadf104fa5fb5e1` (`tests/test_service_auth_route_scopes.py`). The four cases exercise actual FastAPI requests using ephemeral RSA/JWKS credentials and synthetic fixtures: `evidence.read` `evidence.write` token separation on FHIR validation and synthetic lab transformation. The test commit's six workflows were in progress at the last check; no result for this new head is claimed yet.
- PR #86 exact head `b914074e06889fae1ba7b7f58faf3a061ee05d8f` had all six project workflows complete successfully (run IDs `46167356556`, `46167356534`, `46167356543`, `46167356586`, `46167356479`, and `46167356463`). This is evidence for the prior tracker head; this append-only update will trigger a fresh PR #86 validation cycle.
- PR #87 and PR #86 review endpoints both returned no submitted reviews. GitHub reports `main.protected=false` and required status checks disabled on the branch object. A direct branch-protection API request is forbidden to the connected integration (HTTP 403), so ruleset details cannot be independently read through this connection. Issue #28 remains an owner/admin action; no merge was attempted.
- No patient data, paid services, remote quantum hardware jobs, live EHR writes, credential changes, or public release publication were used.

## Next bounded actions

1. Recheck all six workflows on PR #87 exact head `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`; inspect and repair any route-level JWT scope test failure before requesting review.
2. Recheck PR #86 after this tracker append; retain the exact tracker commit and all six workflow results.
3. Obtain independent PR review and have the repository owner enable/verify required main branch protections before merging either PR.
4. After the authorization PR is reviewed and safely integrated, move to synthetic FHIR/OMOP/DICOM conformance and disposable PostgreSQL/Neo4j migration/restore tests. Do not describe these as certification.
5. Continue clean-host offline installation and signed artifact verification; no distribution publication without explicit authorization.


## Latest engineering run — 2026-11-28 17:55 UTC

- PR #87 current head `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`: all six required workflows passed (TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, QRCE Offline Workstation Real Integrations, Synthetic Imaging Tools). The originally requested `f9386dc78c14af6d324b141d07a21978deb134c2` also has all six passing. Additional current-head checks passed, including Windows packaging, dependency audit, route/security analysis, synthetic imaging, MONAI metrics, and OHIF research build.
- PR #87 remains open; no independent review is recorded. Main metadata reports `protected=false`. Branch-protection GET returns HTTP 403 to the connected integration, and no branch-protection/ruleset write action is exposed. Issue #28 remains an administrator action. A status comment was added to PR #87 and issue #28; no self-approval, protection bypass, or merge was attempted.
- PR #88 opened: [deterministic local two-qubit statevector VQE](https://github.com/ATphobia22/TMRDS/pull/88), branch `feat/local-vqe-statevector-20261128`. Adds a NumPy CPU statevector simulation for the synthetic Hamiltonian `H = -Z0 Z1 - X0 X1`, bounded deterministic grid VQE, exact 4x4 eigenspectrum comparison, normalized statevector receipt, canonical SHA-256 digest, tests, offline CLI runner, and documentation. This is a mathematical software benchmark only; no molecular/clinical input, PHI, external service, paid compute, IBM/Braket hardware, or quantum-advantage claim is involved.
- PR #88 head `8cc953b559a669d6a914ad85d443ac7ff504656c`: CI was still queued/in progress at the time of this update; do not mark the new simulator as CI-verified until all six workflows finish on this exact head. No local repository test run is claimed.
- Distribution evidence on PR #87 current head: Windows Python 3.11 offline wheelhouse job passed. Artifact `tmrds-offline-python311-win-x64-research-preview`, ID `15273694304`, 50,419,049 bytes, expires 2026-12-05. The workflow explicitly describes this as a portable Python wheelhouse, **not** a standalone executable. It checksum-verifies wheels, installs in offline no-index mode, and exercises real pydicom MR pixel data, Biopython FASTQ, RDKit SDF, and pypdf.
- Interoperability status remains research-only: FHIR validation is synthetic-only and caller tags are not independent de-identification proof; OMOP/DICOM still require end-to-end conformance and round-trip evidence. Clinical deployment, live EHR write-back, signed public release, and regulatory claims remain blocked.

## Next bounded actions

1. Recheck PR #88's six workflows on exact head `8cc953b559a669d6a914ad85d443ac7ff504656c`; inspect test/build failures and repair with regression tests.
2. Obtain independent maintainer reviews for PRs #86, #87, and #88; an authorized repository administrator must enable and demonstrate main branch protection under issue #28.
3. Integrate the local simulator into a governed QRCE research interface only after the PR is reviewed and merged; keep it separated from biomedical result generation.
4. Continue synthetic FHIR/OMOP/DICOM round-trip testing and disposable-database migration/restore validation; record each exact fixture/version and outcome.
5. Verify Linux/macOS/Windows clean-host installation, artifact checksums, SBOM/provenance, signing and signature verification. The existing Windows artifact is a wheelhouse preview, not a signed standalone release.


## Latest engineering run — 2026-11-28 17:59 UTC

- PR #87 head `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`: all six required workflows passed. PR #87 remains open with zero submitted reviews.
- PR #88 head `8cc953b559a669d6a914ad85d443ac7ff504656c`: all six required workflows passed (TMRDS CI, TMRDS Security and Interoperability, TMRDS CodeQL, TMRDS Supply Chain Security, QRCE Offline Workstation Real Integrations, Synthetic Imaging Tools). All 13 job-level checks are successful, including Windows packaging, dependency audits, Python/Actions analysis, synthetic imaging, MONAI metrics, public documents, OHIF build, local workstation policy contract, CodeQL, and full test job.
- PR #88 full CI test job: 594 passed, 28 skipped, 16 deselected, 58 subtests passed. The same job passed compileall, Docker Compose config, Docker image build, container liveness, and focused IBM quantum adapter/ledger tests. Security scan and workflow permission validation passed. The dedicated QRCE offline workflow passed local workstation adapter/wheelhouse/swarm tests and doctor command. The synthetic imaging workflow passed the DICOMweb archive exercise and OHIF research build.
- PR #88's local VQE benchmark is implemented, documented and callable offline via `python scripts/run_local_vqe_benchmark.py --grid-points 721`. The CPU statevector run was independently evaluated: theta pi/2, norm 1, VQE energy -2 (floating point), exact diagonalization -2, absolute error 2.22e-16; repeated configurations produce the same SHA-256 digest. This is a synthetic two-qubit mathematical benchmark, not biomedical evidence or physical quantum hardware.
- PR #88 Windows artifact `tmrds-offline-python311-win-x64-research-preview`, ID `15274521589`, 50,419,049 bytes, expires 2026-12-05. It is a verified portable Python wheelhouse, not a standalone executable or signed public release.
- PR #86 tracker update head `a0c12bc1c7cbc6d45a57fc10b6a93133c7dbc484`: most checks passed; synthetic-imaging and OHIF research-build checks were still running at this snapshot. PR #86 remains open.
- PRs #86, #87 and #88 all remain open and have zero submitted reviews. Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; repository branch reports `protected=false`, rulesets endpoint returns an empty list, and branch-protection read remains HTTP 403. Issue #28 is open and has the latest administrative blocker recorded. No merge was attempted.

## Next bounded actions

1. Recheck PR #86's two remaining checks on exact head `a0c12bc1c7cbc6d45a57fc10b6a93133c7dbc484`.
2. Obtain independent maintainer approvals for PRs #86, #87 and #88; repository administrator must establish and demonstrate branch protection/ruleset requirements in issue #28.
3. After PR #87's security scope change is merged through the protected process, add a governed, read-only QRCE interface for the local VQE benchmark; keep it distinct from biomedical claims and leave physical hardware disabled by default.
4. Complete explicit OMOP mapping/round-trip tests and synthetic FHIR version/profile conformance; preserve the successful synthetic DICOMweb evidence as a separate validation result.
5. Validate Linux/macOS clean-host distribution, SBOM/provenance, signing and signature verification. Do not call the Windows wheelhouse a standalone installer or public release.


## Latest engineering run — 2026-11-28 20:37 UTC

- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. Latest main-branch checks were successful; repository branch metadata still reports `protected=false`. The rulesets endpoint returned an empty list; direct branch-protection read returned HTTP 403 to the connected integration. Issue #28 remains an owner/admin action.
- Current open PRs and exact heads were re-inspected. PR #86 tracker: `3dced63aae201314398673cd2c9a69a11dd77149` (13/13 checks successful); PR #87 auth scopes: `775a34ba03659500fb2f9b14bfadf104fa5fb5e1` (13/13 successful); PR #88 local VQE: `8cc953b559a669d6a914ad85d443ac7ff504656c` (13/13 successful); PR #89 hash-chain evidence ledger: `18d47e1422e19ec64a713aa2e4b4b8e1c6073113` (13/13 successful); PR #90 FHIR/OMOP: `5b535117af0c22377cf7c0a01e3a033037f2bf1b` (13/13 successful, remains draft); PR #91 distribution signing: `83c3068ca356d16d73928779122bffb8bb49a8ba` (12/13 checks completed successfully; OHIF research build still in progress at snapshot).
- All six PRs remain open. Review endpoints returned zero submitted reviews for each. No merge was attempted.
- PR #91 added strict Ed25519 distribution metadata validation. Test-first commit `dac0c082e84e6bfd1068da3db099dfbca69c6ccd`; implementation `8f97518168830f04b4ac6cd48c47a8baf305e325`; duplicate-key fixture correction `83c3068ca356d16d73928779122bffb8bb49a8ba`. The validator now rejects duplicate JSON object keys, unknown/missing top-level/package/claims/file/signature fields, and any attempt to elevate clinical validation, efficacy, or quantum-advantage claims. It rejects claim escalation before signing.
- The first implementation-head security run found one defective test fixture: the duplicate-key replacement did not match the last key in sorted JSON. The fixture was corrected, and the latest exact-head hosted non-integration suite passed: **601 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning** (run `46187230468`). TMRDS CI `46187230442`, Security/Interoperability `46187230468`, Supply Chain `46187230467`, CodeQL `46187230434`, and Offline Workstation `46187230440` all passed. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker build and API liveness also passed.
- Windows Python 3.11 x64 package artifact on PR #91: `tmrds-offline-python311-win-x64-research-preview`, artifact ID `15279214997`, 54,473,679 bytes, expires 2026-12-05. The package inventory manifest was generated and verified. Artifact remains unsigned; no publisher key or public release was created.
- Synthetic Imaging Tools run `46187230478` had synthetic DICOMweb tests, MONAI metrics and public-document tests successful; OHIF `yarn install` was still running, with build and research-mode verification pending. Do not count the full imaging workflow as passed until this exact head completes.
- No local runner result is claimed. No PHI, external AI/quantum submission, paid hardware, live EHR write, credential mutation, or public release publication occurred.

## Next bounded actions

1. Recheck OHIF build and all PR #91 checks at exact head `83c3068ca356d16d73928779122bffb8bb49a8ba`; repair any real failure with a regression test.
2. Obtain independent reviews for PRs #86–#91. No review is recorded for any current PR.
3. Have a repository administrator configure and demonstrate main ruleset enforcement under issue #28. Do not bypass protections or merge while `main.protected=false`.
4. After owner-controlled protection and independent approvals, integrate the least-privilege auth PR (#87) before dependent protected workflow changes; then review the ledger (#89), interoperability (#90), isolated VQE research (#88), distribution (#91), and tracker (#86) in dependency order. Re-run checks on each exact merge candidate.
5. Continue Linux/macOS distribution and clean-host verification only after the Windows package contract is stable. The current Windows wheelhouse is not a standalone executable and is not signed.


## Latest engineering run — 2026-11-28 21:37 UTC

- Scope remains exclusively `ATphobia22/TMRDS`; no TSM or River Valley work was performed.
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. No merge or main-branch write occurred.
- Re-inspected all six open PRs (#86–#91), current main ref, recent workflow runs, PR review submissions, issue #28 and the repository rulesets endpoint. No submitted independent reviews were returned for PRs #86–#91. PR #91 is open and not merged.
- PR #91 was extended with a cross-platform, standard-library-only allowlisted package assembler:
  - `scripts/assemble_offline_distribution.py` copies only explicit application files and directory trees, rejects symlinked/special files, refuses symlinked output paths, constrains output to a child of the repository workspace, rejects source/output overlap and refuses non-empty destinations.
  - Target labels are checked against the actual x86_64 Windows/Linux build host to prevent mislabeled artifacts.
  - Windows packaging now uses the same assembler as Linux.
  - `.github/workflows/qrce-offline-workstation.yml` adds an Ubuntu 24.04 x86_64 / Python 3.11 wheelhouse build with offline `--no-index` install, real reader tests, inventory generation and unsigned artifact upload.
  - New `tests/test_distribution_assembly.py` covers allowlist-only copying, stable inventory ordering, missing inputs, symlinked sources/output, source/output overlap, non-empty output refusal, output confinement and target-label mismatch.
  - `docs/operations/portable-offline-workstation.md` and `docs/operations/ci-release-gates.md` document the Linux preview and unsupported macOS/ARM64 targets.
- PR #91 latest head: `6d0133340423a63d5245eccc0f18a27c78cbcb6e`. Commit sequence after the previously verified Windows-only head includes assembler `5a51e8bd7a2e71aab48e79ef7ac2de2a1311654f`, assembly tests `39687f27d8dfcfb97bb5ca001dbf4f99c2fcf991`, symlink output hardening `f93d64b18166b7d0c5b5c955433f9a339bb388fd`, Linux workflow `b648f2a03bedc5d23b92646acc4a846c2a38bb87`, Linux docs `3b789ba8bbc5c8b65db82a1283f1e75bc3a45707`, CI gate docs `a24c816625bfd6ab10609d09f1d4744008ae2648`, symlink regression `87a639e2ef26ca1872fd2486631a91b5980edb8a`, output confinement `56c475b471ab71fa6b8f977cee81032399f8b0b0`, outside-output test `9be8552de914bc5ab358c1dceab3972df8ca5c4c`, host-target validation `46281c550bf87ae6f5ab11bdfa433ba1ab9d71d9`, and target test `6d0133340423a63d5245eccc0f18a27c78cbcb6e`.
- Exact-head workflows were queued/pending at inspection: TMRDS CI run `46192422471`, Security and Interoperability `46192422472`, CodeQL `46192422490`, Supply Chain Security `46192422478`, Synthetic Imaging Tools `46192422477`, and QRCE Offline Workstation Real Integrations `46192422470`. The offline workstation run had only its `local-policy-contract` job queued at that point. **No passing result or Linux artifact is claimed for this new head yet.**
- Earlier Windows artifact `tmrds-offline-python311-win-x64-research-preview`, artifact ID `15279214997`, remains evidence for its earlier verified head only; it is not evidence for the new cross-platform assembler.
- No local test execution is claimed. Hosted CI is the verification path for this PR head.
- Issue #28 remains open. Repository metadata still reports `main.protected=false`; the rulesets endpoint returns an empty list. The connected GitHub integration exposes no branch-protection/ruleset write action and cannot read branch protection (HTTP 403). Do not merge or bypass protections.

## Next bounded actions

1. Recheck all six workflows for PR #91 exact head `6d0133340423a63d5245eccc0f18a27c78cbcb6e`; inspect Linux and Windows packaging logs, correct failures, and record artifact IDs only after successful exact-head runs.
2. Recheck PRs #87–#90 on their current heads and retain exact workflow/review evidence; do not substitute prior-head green checks.
3. Obtain independent review and owner-configured branch protection before any merge. Keep issue #28 open until a failing check is demonstrated to block merge.
4. After Windows/Linux CI passes, perform clean-host install and signed verification only with an independently controlled release key; do not create keys, publish releases, or claim macOS/ARM64 support without separate work and authorization.
5. Continue only the next uncovered release blocker; avoid duplicate implementations while PRs #87–#91 remain open.


## Verification checkpoint — 2026-11-28 21:38 UTC

- PR #87 exact head `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`: all six PR workflows completed successfully (TMRDS CI, Security and Interoperability, CodeQL, Supply Chain Security, QRCE Offline Workstation Real Integrations, Synthetic Imaging Tools).
- PR #88 exact head `8cc953b559a669d6a914ad85d443ac7ff504656c`: all six workflows completed successfully.
- PR #89 exact head `18d47e1422e19ec64a713aa2e4b4b8e1c6073113`: all six workflows completed successfully.
- PR #90 exact head `5b535117af0c22377cf7c0a01e3a033037f2bf1b`: all six workflows completed successfully. PR #90 remains draft.
- PR #91 exact head `6d0133340423a63d5245eccc0f18a27c78cbcb6e`: Security and Interoperability run `46192422472` and Supply Chain Security run `46192422478` succeeded. TMRDS CI run `46192422471` was still in progress (Docker build active after successful compile, workflow-security, secret scan, route audit and Compose validation). QRCE Offline Workstation run `46192422470`, Synthetic Imaging run `46192422477`, and CodeQL run `46192422490` were queued. No exact-head 13/13 result or new artifact is claimed.
- PR #86 tracker head before this checkpoint: `be3091236213dd14c658ce5ff2a81f21556a5dc8`; this update advances the documentation branch and will require its own fresh checks. No independent review submissions were returned for PRs #86–#91.
- Repository branch endpoint confirms `main.protected=false`; required status-check enforcement is off. Rulesets endpoint returns `[]`. Branch-protection GET remains HTTP 403 to this integration, and no branch-protection write action is available.
- A local Git clone attempt could not resolve `github.com` in the execution container. No local test/build run is claimed; hosted GitHub Actions remains the available verification path in this run.
- No merges, live EHR writes, paid services/hardware jobs, credential changes, PHI transmission, or public releases were performed.


## Follow-up verification — 2026-11-28 21:39 UTC

- PR #91 remains at exact head `6d0133340423a63d5245eccc0f18a27c78cbcb6e`.
- TMRDS CI run `46192422471`: **success**. Docker build, API liveness, focused IBM Quantum adapter/job-ledger tests, and the full non-integration unit suite passed.
- Security and Interoperability run `46192422472`: **success**.
- Supply Chain Security run `46192422478`: **success**.
- QRCE Offline Workstation run `46192422470`: its `local-policy-contract` job passed, including `tests/test_distribution_assembly.py` and `scripts/qrce_offline_workstation.py doctor`. The dependent Windows and Linux packaging jobs were still queued; neither platform artifact is verified yet.
- CodeQL run `46192422490`: in progress. Synthetic Imaging run `46192422477`: queued.
- No new package artifact was available at this checkpoint. The earlier Windows artifact remains tied to its older source commit.
- PR #91 still has no independent review; main protection remains disabled. No merge or public release was performed.


## Offline SBOM implementation and verification checkpoint — 2026-11-28 22:43 UTC

PR #91 adds a deterministic offline CycloneDX component inventory to both x86_64 packaging targets.

### Implementation

- Test-first SBOM contract: `cf0c282c32d87b019ffe7f63c367b970a9374f36`.
- Generator and initial strict validation: `ec8166de0c51a46d8ec6718d092b6fd4c0dbb73d`.
- Output/path hardening and platform-aware tests: `41bb57fec1453b2090ec43d35331d497ec2e3bd9`, `64ba5cf4ee9adcaabf14dfeaab45bd6872ef0903`, `3f5234ebd3a53bc9419f16d87006313f489649d5`.
- Workflow and documentation: `c3744c095e34d2c48e0224cfc40eb12f353737bd`, `9d4ea1d5587183a9584793e4c39f82075689cc11`, `5eb3dc82113f0d111b1f2516f5e4a05897b20e61`, `9670d5fdffec5f4fd4501348bb3d889f2371f386`.
- Preserve SPDX License-Expression and ship generator: `0dc6d6b4a4594b092c4ab421ce40ceb51e695580`, `7db3bb216ee3db4f4a6492f81aff0825fd566cbf`, `8c0518d988feb0d27bbe4252f36f326d5211db69`, `846cc28bcbdbf6ea7b52f9da6f9cf9bea7aab58d`.
- Bind provenance to PR head SHA or push SHA: `cb9a5f38d8f25920432ab5c898c4a15f7a3186ce`.
- Enforce package-root confinement and packaged CLI test: `58cf5f44e1a9fbf074f381b926bc7c0aa715b6e3`, `268a48ca0e938e85595d405ccf65775104acbc79`, `cbc90034e7f9c424dbb79c1b7b7e46059e7556fd`, `a181674dd8a2ff6509b1bc70605856529719fa5a`.
- Correct direct-script sibling import after packaging exposed ModuleNotFoundError: `f2933487024e0a2cc5b0f05de19fd798082304f1`; correct the generated import-block syntax in `6412976464a4075ea2e1c342d4c9814ebd938161`.

The SBOM records exact wheel SHA-256 values, PURLs, wheel metadata, source commit, target, and wheelhouse-manifest digest. It is deterministic for identical inputs and is included before the full distribution manifest, so a future operator signature will cover it. It explicitly reports a component inventory only: no dependency graph, vulnerability audit, independent license review, or license approval is claimed. The generator rejects wheelhouse tampering, duplicate JSON keys, unsafe ZIP paths, symlinked paths, duplicate normalized packages, invalid target/commit, and output outside the package root.

### Verification and discovered failure

- Current PR #91 head: `6412976464a4075ea2e1c342d4c9814ebd938161`.
- Security and Interoperability run `46197949984`: **success**; full non-integration suite **620 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- QRCE Offline Workstation run `46197950044`: `local-policy-contract` **success**, including the packaged CLI regression; **34 passed, 4 skipped, 1 warning**. Windows and Linux packaging jobs were still in progress at this checkpoint.
- Offline Specialist Workstation run `46197949987`: **success**.
- TMRDS CI run `46197950071`: in progress.
- CodeQL run `46197949995`: Actions analysis passed; Python analysis in progress.
- Supply Chain run `46197950000`: dependency review passed; locked dependency audit queued.
- Synthetic Imaging run `46197949983`: queued.
- On prior head `cb9a5f38d8f25920432ab5c898c4a15f7a3186ce`, both platform packaging jobs failed at SBOM CLI invocation with `ModuleNotFoundError: No module named 'scripts'`. The failure was traced to executing a file from the scripts directory; the import fallback and a packaged-CLI subprocess regression test were added. The current-head local-policy contract passes, but the current-head Windows/Linux package jobs must finish before this correction is considered platform-verified.
- No SBOM-enabled artifact ID is claimed at this checkpoint.

### Integration state

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad` and `protected=false`; repository rulesets remain empty and branch-protection GET remains HTTP 403 to this integration. PR #91 remains open with no independent review. PRs #86–#91 remain open; no merge was performed. No publisher key was created or used, no PHI was transmitted, no paid hardware/service was used, and no public release was published.

Next gate: complete current-head Windows/Linux package builds, inspect the generated CycloneDX files and final package manifests, record artifact IDs/digests, then obtain independent review and owner-configured branch protection before integration.


## SBOM-enabled Windows/Linux artifact verification — 2026-11-28 22:45 UTC

Current PR #91 head remains `6412976464a4075ea2e1c342d4c9814ebd938161`.

### Exact-head hosted CI

- TMRDS CI run `46197950071`: success; **620 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM Quantum adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker image build and API liveness passed.
- Security and Interoperability run `46197949984`: success; **620 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL run `46197949995`: both Python and GitHub Actions analyses succeeded.
- Supply Chain Security run `46197950000`: dependency review and pinned test/runtime audits succeeded; pip-audit reported no known vulnerabilities.
- Offline Specialist Workstation run `46197949987`: success.
- QRCE Offline Workstation run `46197950044`: all three jobs succeeded. Local policy **34 passed, 4 skipped, 1 warning**; Windows packaging **52 passed, 1 warning**; Linux packaging **52 passed, 1 warning**. Both platform builds generated CycloneDX SBOMs and SHA-256 distribution manifests and verified the unsigned inventories.
- Synthetic Imaging run `46197949983`: all four jobs succeeded — MONAI metrics, public-documents, OHIF research build, and synthetic-imaging. All seven PR #91 workflow runs are green on exact head `6412976464a4075ea2e1c342d4c9814ebd938161`.

### Downloaded artifact and manifest verification

GitHub artifact ZIPs were downloaded into the execution container. Their computed SHA-256 digests exactly matched the GitHub Actions artifact metadata. Both ZIPs were extracted; the SBOM and package manifest were inspected; the packaged verifier was run independently against each extracted directory and returned exit code 0.

| Platform | Artifact ID | Size | ZIP SHA-256 | Expiry |
|---|---:|---:|---|---|
| Linux x86_64 | `15284561319` | 64,110,378 bytes | `1ada2486dc79d2224c927e3f5977a580832e5ef575b42110ab078862c7d3c589` | 2026-12-05 22:42:59 UTC |
| Windows x64 | `15283399983` | 54,480,890 bytes | `d06d98704c9c46cbd771e008dd7b4780ebc09b569f3fbf947c33d673050aecf2` | 2026-12-05 22:43:09 UTC |

Both packages contain 49 ZIP entries: 48 inventory records plus the distribution manifest. Each manifest identifies source commit `6412976464a4075ea2e1c342d4c9814ebd938161`, the correct target and the SBOM. Each CycloneDX 1.6 file contains 9 wheel components with the exact wheel SHA-256 values and explicit `license-review=not-performed` and `component-inventory-only` declarations. The packaged verifier reports `inventory_verified_not_signed`; no signature was generated.

The artifact links are available in PR #91 and directly at:
- [Linux research-preview artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46197950044/artifacts/15284561319)
- [Windows research-preview artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46197950044/artifacts/15283399983)

### Integration and remaining gates

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad` with `protected=false`; repository rulesets remain empty and branch-protection GET returns HTTP 403 to this integration. PRs #86–#91 remain open and no independent review submissions were returned. No merge was performed. PR #91's six non-imaging workflows are green; OHIF research build remains the only active workflow job at this checkpoint.

These are unsigned research-preview packages, not standalone executables or public releases. The existing publisher key and independently distributed fingerprint are still required for signing; no key was created or changed. macOS/ARM64 packaging, clean-host install/restore validation, independent review, owner-configured branch protection and final external privacy/safety review remain open. No PHI, live EHR writes, paid services/hardware jobs, or public release publication occurred.

Next gate: finish OHIF research build, then obtain independent review and owner-configured branch protection before integration. Do not merge or publish unsigned artifacts as a release.


## Latest engineering run — 2026-11-28 — pre-extraction artifact verifier

### Repository and PR inspection

- Repository: `ATphobia22/TMRDS`, default branch `main`.
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; no main-branch write or merge occurred.
- PR #86 tracker head before this update: `a715111db6efacb98c7a3505b9f3e6166bc71e99`; its six PR-triggered workflows were successful.
- PR #87 authentication scopes: `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`; six workflows successful.
- PR #88 local two-qubit VQE: `8cc953b559a669d6a914ad85d443ac7ff504656c`; six workflows successful.
- PR #89 evidence hash-chain ledger: `18d47e1422e19ec64a713aa2e4b4b8e1c6073113`; six workflows successful.
- PR #90 FHIR/OMOP subset: `5b535117af0c22377cf7c0a01e3a033037f2bf1b`; six workflows successful; remains draft.
- PR #91 distribution: latest exact head `3225d02ece3bf17175c634d647791cef80fc846d`; all seven workflows successful.
- PRs #86–#91 remain open. Review-submission queries returned no independent reviews. No merge was attempted.

### New bounded implementation: pre-extraction artifact ZIP verification

PR #91 now includes:

- `scripts/verify_offline_artifact.py`: standard-library-only host-side verifier that requires an expected SHA-256 supplied independently from GitHub artifact metadata before extracting a ZIP.
- `tests/test_offline_artifact_archive.py`: synthetic cases for valid extraction, digest mismatch, traversal/absolute/drive paths, backslash and Unicode normalization, symlinks, special files, duplicate/case-colliding entries, file/directory collisions, size/count/ratio limits, CRC failures, output overwrite and invalid limit values.
- QRCE offline workflow integration for the local policy, Windows and Linux test commands.
- Updated offline workstation documentation with GitHub artifact metadata retrieval and Windows/Linux invocation examples.

The verifier rejects unsafe ZIP members, validates CRCs while streaming, caps archive/member/total sizes and compression ratios, checks the archive digest again after extraction, uses `O_NOFOLLOW` where supported, sanitizes executable modes, and refuses to overwrite an existing output directory. It is intentionally a source-checkout host tool rather than its own bootstrap inside the unverified ZIP. It reports `publisher_signature_verified=false`: the GitHub ZIP digest is integrity evidence, not publisher authentication.

Implementation sequence:
- Test-first contract: `031a6942573eae5edfd84eac7988b8884bf0c789`.
- Initial verifier: `fe348ae1bb836e9e68d167213ce20c4c2b6d5800`.
- No-follow archive open hardening: `254ba07b1c01052ddb67816b02144d10583094e2`.
- Workflow integration: `8499068e2bab38775b6d37d19032b297fa9a18ef`.
- Fixture corrections: `f5ecc62f31cd1c6b5e096470bdf762e2ff231f74`, `e5440419d6ab57c5976c6e21dfe23fcf1687f3f0`, and final portable backslash assertion `3225d02ece3bf17175c634d647791cef80fc846d`.
- Documentation: `ae0c5245af7ed8dbbb8dc5fb356b91a68ac8d7b0`, then PowerShell/fetch example correction `f713ecb3f86e7255f91b85ce5ef95703b59397f1`.

The first Windows exact-head run exposed a platform-specific test-fixture issue: the ZIP round-trip did not preserve the backslash member name as expected. The test was changed to call the path validator directly, independent of host ZIP normalization. The corrected Windows/Linux exact-head packaging tests passed. This was a test-fixture correction, not a bypass or skipped test.

Local test execution in the model container: **18 passed** on Python 3.13.5. Python 3.11 was not installed locally; hosted GitHub Actions Python 3.11 results below are the platform verification evidence.

### Exact-head hosted verification — PR #91

Exact head: `3225d02ece3bf17175c634d647791cef80fc846d`.

All seven workflows succeeded:
- TMRDS CI run `46203469341`: **638 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; Docker build/API liveness and focused IBM adapter/job-ledger tests passed.
- Security and Interoperability `46203469410`: success.
- CodeQL `46203469355`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46203469408`: dependency review and locked dependency audit succeeded.
- Offline Specialist Workstation `46203469374`: success.
- QRCE Offline Workstation `46203469482`: local policy succeeded; Windows packaging **70 passed, 1 warning**; Linux packaging **70 passed, 1 warning**.
- Synthetic Imaging Tools `46203469338`: synthetic imaging, public documents, MONAI metrics and OHIF research build succeeded.

### New exact-head distribution artifacts

Both artifacts were downloaded from GitHub Actions, checked against their artifact metadata digests with the host-side verifier, safely extracted, and then checked with the package's unsigned inventory verifier.

| Platform | Artifact ID | Size | ZIP SHA-256 | Expiry |
|---|---:|---:|---|---|
| Windows x64 | `15286628184` | 54,481,945 bytes | `a82398b10407e0bf70a3a4097440bb4e746a61681d0e8cc27a22852d42ebd24e` | 2026-12-05 23:51:23 UTC |
| Linux x86_64 | `15285988138` | 64,111,432 bytes | `a6b1ebadb29f788d99349221faa1eb7eadd9d0cfca69857a996ba67c181a07c5` | 2026-12-05 23:50:58 UTC |

Each archive verified to `artifact_sha256_verified_and_extracted`, with 49 ZIP entries (48 inventoried package files plus the top-level distribution manifest). The extracted manifest verifier returned `inventory_verified_not_signed` for 48 files. Both artifacts remain unsigned research previews; no Ed25519 publisher signature was created. They are portable Python 3.11 wheelhouses, not standalone executables.

### Owner/admin and external gates

- Issue #28 remains open. The previous verified repository state was `main.protected=false`; the connected GitHub integration exposes no branch-protection/ruleset write action and branch-protection read has returned HTTP 403. Owner/admin must configure and demonstrate PR/review/check enforcement, stale-approval dismissal, resolved conversations and force-push/deletion restrictions.
- No independent reviews were returned for PRs #86–#91.
- No merge, public release publication, credential change, paid service/hardware job, live EHR write or PHI transmission occurred.
- No clinical efficacy, quantum advantage, hardware execution or regulatory-compliance claim is made.

### Next actionable tasks

1. Repository owner configures and demonstrates main branch protections under issue #28; keep the issue open until a failing check is shown to block merge.
2. Obtain independent reviews for PRs #87–#91 and #86; recheck exact heads and all required checks before each authorized merge.
3. After integration, perform a clean-host install from the Windows/Linux artifact using the out-of-band ZIP digest and operator-controlled Ed25519 key/fingerprint; do not use the package's own unverified crypto wheel as the trust bootstrap.
4. Keep macOS/ARM64 unsupported until a matching runner, wheel profile and clean-host test are implemented.
5. Continue with the next uncovered release gate only; avoid duplicate distribution/signing work while PR #91 is open.


## Latest engineering run — 2026-11-29 — Windows archive device-name hardening

### Repository state

- Repository: `ATphobia22/TMRDS`, default branch `main`.
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; no merge or main-branch write occurred.
- PR #91 remains open, non-draft, mergeable, and based on the unchanged main SHA. Exact PR head: `aff0d76c274fae9fd45b5d95ce573ad84cf815b8`.
- PRs #86–#91 remain open. Review submissions remain empty; no independent approval was found.
- Main branch-protection read returned HTTP 403 to the connected integration; repository rulesets endpoint returned an empty list. Issue #28 remains open for owner/admin action.

### New bounded implementation

PR #91 adds Windows reserved-device-name rejection to `scripts/verify_offline_artifact.py` and a dedicated regression suite at `tests/test_windows_reserved_device_paths.py`.

The ZIP path validator now rejects reserved DOS device aliases in any path component, including:
- Microsoft-documented `COM¹`, `COM²`, `COM³`, `LPT¹`, `LPT²`, and `LPT³`, in addition to the numbered COM/LPT names already blocked.
- `CONIN$` and `CONOUT$` as additional conservative console-device aliases.
- Case variants and names followed by an extension.

The 12-case synthetic regression suite is included in the local policy contract and both Windows and Linux packaging test commands. Microsoft’s Win32 naming guidance explicitly reserves the superscript COM/LPT forms and says extensions do not make reserved device basenames safe: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file

Implementation sequence on PR #91:
- Test-first commit: `b6ee5f7bcafff8b6078bb0bb7ea4fa324bba9725`.
- Device-name implementation: `79eebf6d181a5cf4cbf7a3239b81a1bb30e19bc5`.
- Follow-up source-escaping correction preserving the digest regex, NUL check, and single-backslash check: `7e1dd844a45f0850afe6decbee3791f928bd6c54`.
- Windows/Linux/local-policy workflow integration: `aff0d76c274fae9fd45b5d95ce573ad84cf815b8`.

A focused local Python exercise of the path rule passed all 12 aliases and the digest/NUL/backslash regression assertions. This is not a substitute for the full repository test suite; hosted CI below is the platform evidence.

### Exact-head hosted verification — PR #91

Exact head: `aff0d76c274fae9fd45b5d95ce573ad84cf815b8`.

All seven PR-triggered workflows completed successfully on the exact head:

| Workflow | Run ID | Status at snapshot |
|---|---:|---|
| TMRDS CI | `46207736878` | Success |
| Security and Interoperability | `46207736864` | Success |
| CodeQL | `46207737061` | Success |
| Supply Chain Security | `46207736909` | Success |
| Offline Specialist Workstation | `46207736831` | Success |
| QRCE Offline Workstation | `46207736907` | Success |
| Synthetic Imaging Tools | `46207736921` | Success; all four jobs completed |

- TMRDS CI: **650 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Docker build/API liveness and focused IBM adapter/job-ledger tests passed.
- Local offline policy contract: **64 passed, 4 skipped, 1 warning**.
- Windows packaging test set: **82 passed, 1 warning**.
- Linux packaging test set: **82 passed, 1 warning**.
- Security/Interoperability, CodeQL Python/Actions analyses, dependency review and locked dependency audit completed successfully.
- OHIF research build completed successfully: frozen Yarn dependency installation, `yarn build`, and the built-output research-mode assertion all passed.

### New exact-head Windows/Linux artifacts

Both artifacts were downloaded from GitHub Actions into the execution environment and independently inspected outside the packaging jobs.

| Platform | Artifact ID | Size | ZIP SHA-256 | Expiry |
|---|---:|---:|---|---|
| Linux x86_64 | `15288482453` | 64,111,433 bytes | `a2d3bbe0085e646c084f639345121b6f7860645a0085ab2fdd16bea22b97d331` | 2026-12-06 00:44:28 UTC |
| Windows x64 | `15288502363` | 54,481,949 bytes | `39cd337c50067730967bc181eaa351da6e11ae552fb2b2bc434e075090710204` | 2026-12-06 00:44:31 UTC |

Independent checks:
- Computed archive SHA-256 matched the GitHub Actions artifact digest for both ZIPs.
- ZIP CRC validation succeeded; each archive contained 49 entries.
- Each package manifest contained 48 file records; every extracted file size and SHA-256 matched its record, with no unexpected package files.
- Each CycloneDX 1.6 SBOM contained 9 wheel components; all wheel hashes matched both the wheelhouse manifest and the actual wheel bytes.
- Both manifests identify source commit `aff0d76c274fae9fd45b5d95ce573ad84cf815b8` and the correct platform target.
- Research-only claims remain explicit: clinical validation false, clinical efficacy false, quantum advantage false.
- No publisher signature is present. Both remain `manifest_created_not_signed` research-preview artifacts, not public signed releases or standalone executables.

### Merge and release gates

- No PR was merged. PR #91 still has no independent review submission.
- Main remains unchanged and required branch protection is not demonstrated. Keep issue #28 open until an owner/admin configures and verifies required reviews/checks, stale-approval dismissal, resolved conversations, and force-push/deletion restrictions.
- Publisher signing still requires an operator-controlled Ed25519 private key and independently distributed trusted public-key fingerprint. No signing key was created, changed, or used.
- macOS/ARM64 packaging, clean-host installation/restore validation, and independent privacy/security/clinical-safety review remain outstanding.
- No PHI, live EHR writes, paid quantum jobs/services, credential changes, or public release publication occurred.

### Next actionable tasks

1. Finish the OHIF research build and record the final result on exact head `aff0d76c274fae9fd45b5d95ce573ad84cf815b8`.
2. Obtain independent reviews and owner-configured main branch protections before any merge.
3. Add clean-host artifact-download and offline-install validation after the current distribution PR is reviewed; keep the trusted ZIP digest and publisher signature as separate verification layers.
4. Keep macOS/ARM64 unsupported until matching wheel profiles and clean-host tests exist.
5. Continue with one uncovered release gate at a time; do not duplicate the existing signing/SBOM/ZIP-verifier work.


## Latest engineering run — 2026-11-29 01:47 UTC — clean-host offline installation verification

### Bounded implementation on PR #91

PR #91 now includes a clean-host installation verifier for the assembled Windows/Linux Python 3.11 research packages.

New files:
- \`scripts/verify_offline_install.py\`
- \`tests/test_offline_install_verification.py\`

Updated files:
- \`scripts/assemble_offline_distribution.py\` — include the verifier in the explicit package allowlist.
- \`.github/workflows/qrce-offline-workstation.yml\` — run the verifier after package inventory creation on both platforms and include its tests in the local-policy, Windows and Linux jobs.
- \`docs/operations/portable-offline-workstation.md\`
- \`docs/operations/ci-release-gates.md\`

Implementation sequence:
- Test-first clean-install contract: \`a37e3b5ac701a67208be9c72043d6cb973e163b3\`
- Initial verifier: \`0e9773dbb0b0e38412123ac27b842b86f4c70ab6\`
- Provenance regression tests: \`b7a3fa552c0e384014d5239f906dcb04a04ac329\`
- Exact target/source-commit enforcement: \`38bd5f99771ab11022c81fc2a195c66db60fef29\`
- Assembler, workflow and documentation integration: \`96b968ce934c8fd0b49c305e0e3ea87e8547ac4f\`
- Lazy-load signing dependency correction: \`eabe9f1ced5adc6d86cfa05822c659ffeaef7182\`

The verifier refuses unsigned packages by default; CI passes \`--allow-unsigned-preview\` explicitly. A signed package requires both a trusted Ed25519 public key and an out-of-band SHA-256 fingerprint. It also requires the manifest target and full source commit to match explicit arguments before installation.

The verifier creates a temporary Python 3.11 venv, verifies the wheelhouse against the packaged pinned requirements, installs using \`pip --no-index\`, and runs \`pip check\`. It then runs workstation diagnostics, RDKit descriptors, the classical Grover statevector, and synthetic DICOM pixel-QC, FASTA, SDF, PDF and FHIR Observation readers. Python socket and DNS operations are denied before venv site-packages load; this is a Python-level regression guard, **not an OS firewall**.

A first exact-head run failed during test collection because the module imported \`distribution_signing.py\` at module import time, which required cryptography in the minimal local-policy job. The verifier was corrected to lazy-load the signing module only when inventory/signature verification is actually invoked. The final exact head below passed all workflows.

### Exact-head hosted verification

PR #91 exact head: \`eabe9f1ced5adc6d86cfa05822c659ffeaef7182\`.

All seven PR-triggered workflow runs completed successfully:
- TMRDS CI \`46212678138\`: **658 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM Quantum adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker Compose validation and container/API liveness succeeded.
- Security and Interoperability \`46212678137\`: success.
- CodeQL \`46212678130\`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security \`46212678165\`: dependency review and locked dependency audit succeeded.
- Offline Specialist Workstation \`46212678133\`: success.
- QRCE Offline Workstation Real Integrations \`46212678170\`: success. Local policy contract **72 passed, 4 skipped, 1 warning**; Linux packaging **90 passed, 1 warning**; Windows packaging **90 passed, 1 warning**. Both clean-install steps completed.
- Synthetic Imaging Tools \`46212678123\`: all four jobs succeeded — synthetic imaging, MONAI metrics, public documents, and OHIF research build.

Both platform clean-install reports returned \`offline_install_verified_unsigned_preview\`, with nine verified wheels, all four optional reader components enabled, and these smoke tests passing: isolated venv installation with no index, pip consistency, workstation doctor, RDKit descriptors, classical Grover, synthetic DICOM pixel QC, FASTA, SDF, PDF, and FHIR Observation. Reports explicitly set \`publisher_signature_verified=false\`, \`clinical_validation_completed=false\`, and \`quantum_hardware_used=false\`.

### New exact-head artifacts

Both GitHub Actions ZIPs were downloaded and independently checked against the artifact digests returned by GitHub. The archive digests matched, ZIP CRC validation passed, safe path/type checks passed, and the extracted package inventories/SBOMs were independently verified.

| Platform | Artifact ID | Size | SHA-256 | Expiration |
|---|---:|---:|---|---|
| Linux x86_64 | \`15289689637\` | 64,118,771 bytes | \`5f1b04727f0196900741b3385caff59b1a750fc2be4ccce27c11764a35dca96d\` | 2026-12-06 01:47:02 UTC |
| Windows x64 | \`15290357554\` | 54,489,307 bytes | \`75e2e5670b992195d9ddf018b97542422fe85e2a0deb4d113eab52491b456d78\` | 2026-12-06 01:47:42 UTC |

- [Linux artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46212678170/artifacts/15289689637)
- [Windows artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46212678170/artifacts/15290357554)

Each archive contains 50 ZIP entries: 49 inventoried package files plus the top-level distribution manifest. Each manifest identifies source commit \`eabe9f1ced5adc6d86cfa05822c659ffeaef7182\` and the correct platform target. All 49 file sizes and SHA-256 values matched. Each SBOM contains nine CycloneDX 1.6 wheel components; component hashes match the actual wheel bytes and wheelhouse manifest. The packaged \`distribution_signing.py verify-manifest\` command returned \`inventory_verified_not_signed\` for 49 files on both extracted packages.

Both artifacts remain unsigned Python wheelhouse research previews, not standalone executables or public signed releases. GitHub retention expires them on December 6, 2026; retain verified copies through an authorized distribution process if needed.

### Repository integration and remaining gates

- Main remains \`47739aa5f66c78b5f8a857aa365bebcf6c29bcad\`; no merge occurred.
- PRs #86–#91 remain open; no independent review submissions were returned.
- PR #90 remains draft.
- Repository rulesets endpoint returned an empty list; branch-protection read returned HTTP 403 to the connected integration. Issue #28 remains an owner/admin action.
- No signing key was generated, changed or used. Publisher signing and independent public-key fingerprint distribution remain outstanding.
- The CI fresh-venv smoke test is not a separate clean-OS or physical offline-host installation/restore drill. That external validation remains open.
- macOS/ARM64 packaging remains unsupported.
- Independent privacy, security and clinical safety assessments remain outstanding.

No PHI, live EHR writes, paid quantum jobs/services, credential changes or public release publication occurred. TMRDS remains research software, not a validated clinical device.

### Next actionable tasks

1. Obtain independent reviews and owner-configured branch protection before any merge; recheck exact candidate heads immediately before integration.
2. Complete operator-controlled Ed25519 signing and trusted fingerprint distribution without placing keys in CI or the package.
3. Perform a separate clean-OS offline installation, upgrade/rollback, backup and restoration drill on supported Windows/Linux hosts.
4. Add macOS/ARM64 only if that platform is explicitly supported and receives its own pinned wheelhouse, packaging and clean-host verification.
5. Continue one uncovered release gate at a time; do not duplicate the now-tested Windows/Linux offline-install and SBOM work.


## Offline-install network-guard hardening — 2026-11-29

### Scope and implementation

PR #91 adds test-first hardening to the offline-install verifier's Python-level network guard. The prior bootstrap blocked TCP `connect`/DNS `getaddrinfo` but left UDP `sendto` and direct resolver functions callable. The new bootstrap blocks socket `connect`, `connect_ex`, `bind`, `listen`, `accept`, `send`, `sendall`, `sendto`, `sendfile`, and `sendmsg` where available, plus `getaddrinfo`, `gethostbyname`, `gethostbyname_ex`, `gethostbyaddr`, `getnameinfo`, and `getfqdn`.

- Test-first commit: `4d1a81c35ccf44e1bf5ad109da53b126e3ea1b49`.
- Initial implementation commit: `9d1f1ed23ee9cd92a744ca214a457b4d3b13572f`.
- Bootstrap newline correction/final code head: `9eaa256eb3d183669c95e57ec50d99a92d07f905`.
- Final source change is limited to `scripts/verify_offline_install.py` and `tests/test_offline_install_verification.py` relative to the previous verified head `eabe9f1ced5adc6d86cfa05822c659ffeaef7182`.
- The guard is a Python API regression barrier only. It is not an OS firewall and does not prevent native extensions or direct syscalls; deployment still requires host-level network isolation where a strict offline boundary is required.

### Exact-head verification — 2026-11-29

PR #91 exact head: `9eaa256eb3d183669c95e57ec50d99a92d07f905`.

All **15/15 GitHub check-runs** completed successfully:

- TMRDS CI run `46216712774`: **658 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; focused IBM adapter/job-ledger tests **23 passed, 19 subtests passed**; Docker image build and API liveness passed.
- Security and Interoperability `46216712768`: success.
- CodeQL `46216712766`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46216712799`: dependency review and both locked dependency audits succeeded.
- Offline Specialist Workstation `46216712763`: success.
- QRCE Offline Workstation `46216712765`: local policy **72 passed, 4 skipped, 1 warning**; Linux packaging **90 passed, 1 warning**; Windows packaging **90 passed, 1 warning**. Both clean-install reports returned `offline_install_verified_unsigned_preview` with nine verified wheels.
- Synthetic Imaging Tools `46216712816`: synthetic imaging, public documents, MONAI metrics and OHIF research build succeeded. OHIF emitted dependency-peer and bundle-size warnings; browser rendering was not tested.

### New artifacts — downloaded and independently inspected

| Platform | Artifact ID | Size | SHA-256 | Expires |
|---|---:|---:|---|---|
| Linux x86_64 | `15292485221` | 64,118,903 bytes | `3d7b2111113a63d613fed94cb5b26bb645ca58578e6bda717babf9d6e1ca63ed` | 2026-12-06 02:39:14 UTC |
| Windows x64 | `15291354430` | 54,489,444 bytes | `930ca82fa1ea730dfd55d054d0bacdaa1dd06041be1c834be6b87e1487d0b8ce` | 2026-12-06 02:39:43 UTC |

Both ZIPs were downloaded and checked independently. Their SHA-256 values match GitHub artifact metadata; ZIP CRC, safe-path/type/collision checks, all **49** package-manifest file sizes/hashes, and all **9** SBOM wheel hashes passed. Each archive contains 50 entries: 49 inventoried package files plus the top-level manifest. Both manifest targets and source commit match the build. No signature file is present; both artifacts are unsigned research previews, not publisher-authenticated releases.

### Integration and safety status

- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`.
- PR #91 remains open, unmerged, and without an independent review submission.
- PR #86 tracker head before this update: `f792133860070a6c2418fc4685a01cf980e741b5`; its new checks must finish before this tracker checkpoint is considered CI-verified.
- Repository rulesets endpoint returns an empty list; branch-protection GET returns HTTP 403 to the connected integration. Repo metadata reports admin permission, but the connector exposes no branch-protection write action. Owner/admin configuration and a demonstrated failing-check block remain outstanding.
- No publisher private key was created or used; no public release was published. No PHI, live EHR writes, paid services, or paid quantum hardware jobs were used.


## Artifact source-commit provenance correction — 2026-11-29

### Defect found in the prior packaging workflow

The Windows/Linux packaging jobs used the default `actions/checkout` ref for `pull_request` events while the SBOM and distribution manifest recorded `github.event.pull_request.head.sha`. GitHub's checkout log for prior QRCE run `46216712765`, Linux job `141202481514`, confirms it checked out `refs/remotes/pull/91/merge` and landed on merge commit `b1a6e7e` (the PR head `9eaa256eb3d183669c95e57ec50d99a92d07f905` merged into main `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`). The previous artifacts therefore carried a source-commit label that did not identify the exact checkout commit. Their archive/file hashes remain useful integrity evidence, but that source-commit label was not exact checkout provenance.

### Test-first correction

- Regression tests added first in commit `ed7ae67a85bb1542aa220b5614ab75e7f9d3daac` (`tests/test_distribution_workflow_provenance.py`).
- Red evidence: TMRDS CI run `46221611494` and Security/Interoperability run `46221611520` each failed only the two new Windows/Linux source-provenance assertions; the existing non-integration suite reported 658 passed, 28 skipped, 16 deselected, and 58 subtests passed.
- Implementation commit: `e887c3c4baee5f63f8457e6f0d5f6466099cffd8`.
- Both packaging jobs now explicitly check out `github.event.pull_request.head.sha || github.sha`, then compare `git rev-parse HEAD` with the same expected SHA before assembling or labeling the package. The regression tests run in the local policy and both platform packaging jobs.
- This preserves merge-ref testing in the separate PR CI jobs while ensuring the distributable package's recorded source commit identifies the exact tree used by the packaging job.

### Exact-head verification — PR #91

PR #91 head `e887c3c4baee5f63f8457e6f0d5f6466099cffd8`: **15/15 check-runs passed**.

- TMRDS CI `46221686259`: **660 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; focused IBM adapter/job-ledger tests **23 passed, 19 subtests passed**; Docker build and API liveness passed.
- Security and Interoperability `46221686169`: success.
- CodeQL `46221686152`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46221686162`: dependency review and locked dependency audits succeeded.
- Offline Specialist Workstation `46221686156`: success.
- QRCE Offline Workstation `46221686159`: local policy contract passed; Linux packaging **92 passed, 1 warning**; Windows packaging **92 passed, 1 warning**. Both platform jobs passed the exact-source checkout assertion. Windows fallback tests reported 6 and 4 tests passed.
- Synthetic Imaging Tools `46221686154`: synthetic imaging, public documents, MONAI metrics and OHIF research build succeeded.
- The one platform warning was pytest's standalone-runner `Unknown config option: asyncio_mode`; it did not fail either packaging job.

### New artifacts — downloaded and independently verified

| Platform | Artifact ID | Size | SHA-256 | Expires |
|---|---:|---:|---|---|
| Linux x86_64 | `15293464915` | 64,118,904 bytes | `c3a596af8c6e08301578adfd0e6762d2ee9bc003188dd6697fb76c3c0516f73b` | 2026-12-06 03:44:58 UTC |
| Windows x64 | `15294206880` | 54,489,442 bytes | `1350d8d3d7b46da89a8e1d71969b0906068acc1c1fc74304f4555bb6afbc8a0f` | 2026-12-06 03:45:48 UTC |

- [Linux artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46221686159/artifacts/15293464915)
- [Windows artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46221686159/artifacts/15294206880)

Both ZIPs were downloaded and checked independently. GitHub artifact digests matched local SHA-256; ZIP CRC passed; all **49** manifest file sizes/hashes matched; all **9** SBOM wheel hashes matched the actual wheel bytes. Each archive has 50 entries (49 inventoried files plus the top-level manifest). Both manifests identify source commit `e887c3c4baee5f63f8457e6f0d5f6466099cffd8` and their correct platform target. Both remain unsigned research previews; no publisher signature was created.

### Integration and remaining gates

- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; no merge occurred.
- PR #91 remains open and has no independent review submission.
- PR #86 remains open; this tracker update requires its own exact-head CI recheck.
- Main is currently unprotected (`protected=false`); the rulesets endpoint returned an empty list. Keep issue #28 open for owner/admin configuration and demonstration that failing checks block merges.
- Publisher signing, independent key-fingerprint distribution, separate clean-OS/offline-host installation and recovery drills, and independent privacy/security/clinical safety assessments remain outstanding.

No PHI, live EHR writes, paid quantum jobs/services, credential changes or public release publication occurred. TMRDS remains research software, not a validated clinical device.


## Windows-portable archive filename validation — 2026-11-29

### Gap identified

The pre-extraction ZIP verifier rejected traversal, absolute paths, drive prefixes, backslashes, colons, control characters, trailing spaces/periods, reserved Windows device names, and non-canonical Unicode, but it did not reject the six remaining Win32-forbidden filename characters in every path component: less-than, greater-than, double quote, vertical bar, question mark, and asterisk. Such names are valid on some POSIX filesystems but cannot be materialized as ordinary Windows filenames, so an otherwise digest-valid cross-platform artifact could fail during Windows extraction.

Microsoft's Win32 filename guidance lists the reserved characters and the device-name restrictions: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file

### Test-first correction

- Test-only commit: cc01c3bfed1111f11d551f4f8feaab8e745ed30a.
- Red evidence: Security and Interoperability run 46225667390 and QRCE Offline Workstation run 46225667440 failed on the 12 new parameterized cases (six forbidden characters in both directory and filename components). The QRCE local-policy result was 12 failed, 75 passed, 4 skipped. The full CI run was cancelled after the expected regression failure.
- Implementation commit: 2faea5ea6871c6e2c9265ddd2daedd4a02f6090d.
- Documentation commit: 94e42f1225ef32f95c9a007b9eea1c8e15304839.
- Test-fixture correction: b619952d59fcb254b8e28c8faf4c43027b465d25. This restored the original newline and decomposed-Unicode fixtures after the test-only update had over-escaped them.
- The verifier now rejects all six remaining Win32-forbidden filename characters in every ZIP path component. Existing handling continues to reject colon, slash/backslash misuse, control characters, trailing spaces/periods, and reserved device aliases. A positive test retains ordinary portable punctuation and leading-dot filenames.
- Documentation now explicitly records the Windows portability restriction.

### Exact-head hosted verification — PR #91

Exact head: b619952d59fcb254b8e28c8faf4c43027b465d25. All seven PR-triggered workflows completed successfully:

- TMRDS CI run 46225769205: 673 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning. Focused IBM Quantum adapter/job-ledger tests: 23 passed, 19 subtests passed.
- Security and Interoperability run 46225769242: success.
- CodeQL run 46225769185: Python and GitHub Actions analyses succeeded.
- Supply Chain Security run 46225769224: locked dependency audits and dependency review succeeded.
- Offline Specialist Workstation run 46225769259: success.
- QRCE Offline Workstation Real Integrations run 46225769225: local policy 87 passed, 4 skipped, 1 warning; Windows packaging 105 passed, 1 warning; Linux packaging 105 passed, 1 warning. Both fresh Python 3.11 offline-install reports returned offline_install_verified_unsigned_preview with nine verified wheels.
- Synthetic Imaging Tools run 46225769202: all four jobs succeeded, including OHIF research build and research-mode output verification. Browser rendering remains a separate unperformed validation.

### New artifacts — downloaded and independently inspected

| Platform | Artifact ID | Size | SHA-256 | Expires |
|---|---:|---:|---|---|
| Linux x86_64 | 15295622471 | 64,118,916 bytes | 3f48ada8c177c8c3dbc11d5af78dc443e37ece26a35405c50351ac4a80df2c83 | 2026-12-06 04:41:10 UTC |
| Windows x64 | 15295782070 | 54,489,461 bytes | 2768b41d154ee1f726f8968fc8e22307842a79274b6182233e71901e2228230f | 2026-12-06 04:42:04 UTC |

- Linux artifact: https://github.com/ATphobia22/TMRDS/actions/runs/46225769225/artifacts/15295622471
- Windows artifact: https://github.com/ATphobia22/TMRDS/actions/runs/46225769225/artifacts/15295782070

Both artifact ZIPs were downloaded into the execution environment. Their locally computed SHA-256 digests exactly matched GitHub artifact metadata. ZIP CRC validation passed. Each archive contains 50 entries: 49 inventoried package files plus the top-level distribution manifest. All 49 manifest file sizes and SHA-256 hashes matched. Each CycloneDX 1.6 SBOM contains nine wheel components; all nine SBOM SHA-256 values matched the actual wheel bytes. Both manifests identify source commit b619952d59fcb254b8e28c8faf4c43027b465d25 and the correct platform target.

The packages remain unsigned research-preview Python wheelhouses. Their successful digest and inventory checks do not authenticate a publisher. No publisher private key was created or used.

### Repository integration and release gates

- Main remains 47739aa5f66c78b5f8a857aa365bebcf6c29bcad.
- PRs #86–#91 remain open; PR #90 remains draft. No independent PR review submissions were found.
- The main branch API response still reports protected=false and protection.enabled=false, with required status checks disabled and empty. The repository rulesets endpoint returns an empty list. Direct branch-protection read returns HTTP 403 to the connected integration because its GitHub App installation lacks administration access.
- Do not merge without independent approval and demonstrated owner-configured protection/current-head required checks.
- Operator-controlled Ed25519 signing, independently distributed public-key fingerprint, clean physical-host installation/recovery, and independent privacy/security/clinical safety review remain outstanding.

No PHI, live EHR writes, paid services, paid quantum hardware jobs, credential changes, or public release publication occurred. TMRDS remains research software, not a validated clinical device.


## No-replace artifact extraction publication — 2026-11-29

### Security issue and test-first evidence

The ZIP verifier previously performed a final `target.exists()` check followed by `os.rename(staging, target)`. On POSIX, if another process created an empty destination directory between those operations, `os.rename` could replace that directory. The earlier check therefore did not guarantee the documented no-overwrite behavior.

- Test-only commit: `c2bd870dbd09df5704a63e5ef917a6df8fccc4db`.
- Red evidence: Security and Interoperability run `46230057503`, job `141243640622`, failed only on the new race regression: `DID NOT RAISE ArtifactVerificationError`. The same run reported 673 passed, 28 skipped, 16 deselected, 58 subtests passed, and one warning. This is the expected failure against the prior implementation.
- Implementation commit: `3bd0e2be6a1ec8993dbfd81582f3d35e060526b7`.
- Workflow test-integration commit: `51540cd26b1490aaca7ca42197262cf32cab1a5a`.
- Documentation commit and final PR #91 head: `e5da556a06c8a0b4e794d14a7a27da38241630f3`.

The verifier now reserves the destination with exclusive directory creation before moving verified top-level entries out of its staging directory. If another process wins the destination-creation race, the verifier fails and leaves that path untouched. On POSIX the reserved directory remains owner-only during population and becomes traversable only after completion. On Windows it inherits the parent directory ACL; operators must restrict the destination parent. The destination must not be consumed until the verifier returns success.

The new test is included in the local-policy, Windows packaging, and Linux packaging commands. It does not use patient data or external services.

### Exact-head verification — PR #91

Exact head: `e5da556a06c8a0b4e794d14a7a27da38241630f3`. All seven workflow runs and all 15 check-runs completed successfully:

- TMRDS CI run `46230130094`: **674 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM Quantum adapter/job-ledger tests passed (23 tests, 19 subtests).
- Security and Interoperability run `46230130127`: success.
- CodeQL run `46230130108`: success.
- Supply Chain Security run `46230130179`: success.
- Offline Specialist Workstation run `46230130115`: success.
- QRCE Offline Workstation Real Integrations run `46230130196`: local-policy **88 passed, 4 skipped, 1 warning**; Windows packaging **106 passed, 1 warning**; Linux packaging **106 passed, 1 warning**. Both platform jobs completed source-revision checks, offline install verification, and artifact publication.
- Synthetic Imaging Tools run `46230130109`: success, including OHIF research build.

The test-first failure above is preserved as regression evidence; the final exact head is green.

### New artifacts — downloaded and independently inspected

| Platform | Artifact ID | Size | SHA-256 | Expires |
|---|---:|---:|---|---|
| Linux x86_64 | 15297697019 | 64,119,213 bytes | 434133c0ddb89b087a8d1174e1abc5e5a1612f0d3e8f33b2fbc371b21ade61d4 | 2026-12-06 05:41:21 UTC |
| Windows x64 | 15297379500 | 54,489,752 bytes | f3bff2aee14bc8e5873223f0d4174082ce01f4270b70147fd1d4c00400fb8d98 | 2026-12-06 05:42:09 UTC |

Both artifact ZIPs were downloaded and independently inspected in the execution environment. Their computed SHA-256 values match GitHub artifact metadata; ZIP CRC checks passed. Each ZIP has 50 entries (49 manifest-inventoried package files plus the top-level manifest). All 49 file sizes and SHA-256 hashes matched. Each CycloneDX 1.6 SBOM contains nine wheel components; all nine component hashes matched the actual wheel bytes. Both manifests identify source commit `e5da556a06c8a0b4e794d14a7a27da38241630f3`, the correct platform target, and research-only claims.

The packages remain unsigned research-preview wheelhouses. Digest and inventory verification do not authenticate a publisher. No signing key was created or used.

### Integration status and limitations

- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`.
- PRs #86–#91 remain open; PR #90 remains draft. No independent reviews were submitted for these PRs at the latest review inspection.
- PR #91 remains unmerged despite green CI. Main protection remains an owner/admin action tracked in issue #28.
- Separate physical clean-host installation/recovery, operator-managed publisher signing, independent privacy/security review, and clinical intended-use/regulatory review remain outstanding.

No PHI, live EHR writes, paid services, paid quantum hardware jobs, credential changes, or public release publication occurred. TMRDS remains research software, not a clinically validated device.

## Distribution-security checkpoint — 2026-11-29 06:48 UTC

**Scope:** PR #91 only; TMRDS / QRCE offline research distribution. Main remains unchanged.

### New issue and implementation

A second publication race remained after the earlier exclusive-directory reservation: the verifier created the destination directory and moved verified top-level entries into it one by one. A failure during publication could expose a partially populated destination, and path-based moves could follow a destination path swapped by a concurrent process.

Replaced the multi-step publication with one same-filesystem, no-replace directory rename:

- Windows: `os.rename(staging, target)`, which fails when the destination already exists.
- Linux: `renameat2(AT_FDCWD, staging, AT_FDCWD, target, RENAME_NOREPLACE)`.
- Linux fails closed if libc does not expose `renameat2`; there is no path-based multi-file fallback.
- Staging is created beneath the resolved output parent, so the final rename remains on the same filesystem.
- A complete verified tree becomes visible in one rename; an existing destination is left untouched and failed publication leaves no partial output.

### Test-first evidence and commits

- Test-only commit: `8a774522fb240fd2ecb657b274eed502874646e3`.
- Expected-red run: QRCE workflow `46234820721`, local-policy job `141258415946`; **2 expected regression failures, 87 passed, 4 skipped**. The failures showed the previous publisher did not invoke an atomic no-replace operation.
- Implementation commit: `95b1729d39028821d71b418d0aede696cf425604`.
- Documentation commit / final PR #91 head: `546340cdce90b8ccc4d662f0e6074dd4890fba7f`.
- New tests cover a destination created between preflight and publication and an injected atomic-rename failure; the competing destination remains unchanged and a failed publication leaves no partial output.

### Exact-head CI — `546340cdce90b8ccc4d662f0e6074dd4890fba7f`

All seven PR-triggered workflows completed successfully:

- TMRDS CI `46234900767`: **675 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Docker image build/API liveness and focused IBM adapter/job-ledger tests (**23 passed, 19 subtests**) passed.
- Security and Interoperability `46234900739`: success.
- CodeQL `46234900720`: success.
- Supply Chain Security `46234900886`: success.
- Offline Specialist Workstation `46234900939`: success.
- QRCE Offline Workstation `46234900745`: success; local policy **89 passed, 4 skipped, 1 warning**; Windows packaging **107 passed, 1 warning**; Linux packaging **107 passed, 1 warning**. Exact-source assertions, offline installation smoke tests and pinned-wheel verification passed.
- Synthetic Imaging Tools `46234900849`: all four jobs succeeded, including OHIF research build and built-output research-mode verification.

The known pytest configuration warning is `asyncio_mode` being unknown in the minimal policy job; platform packaging reports the same non-blocking configuration warning. No test was skipped to hide the new regression.

### New exact-head distribution artifacts

Both artifacts were downloaded from GitHub Actions and inspected independently:

- Windows x64: artifact `15299596036`, **54,489,835 bytes**, SHA-256 `136b4aaa37ee5a34da4778ba0c881956fdd447f727860169a13b1030c977dfba`, expires `2026-12-06T06:47:06Z`.
- Linux x86_64: artifact `15299258706`, **64,119,298 bytes**, SHA-256 `8fd02f17cf8675e5159cff8178e71c7f7d203da13ec1f894b875be6ffecc10d8`, expires `2026-12-06T06:46:15Z`.

Independent inspection found: GitHub artifact digest matches; ZIP CRC passes; 50 archive entries; 49/49 manifest files and hashes match; each CycloneDX 1.6 SBOM has nine components and all nine wheel hashes match the actual wheel bytes; both manifests identify source commit `546340cdce90b8ccc4d662f0e6074dd4890fba7f` and the correct target. The packaged `distribution_signing.py verify-manifest` command returned `inventory_verified_not_signed` for all 49 inventoried files on both packages.

**Signature state:** no publisher signature is present. These remain unsigned research-preview wheelhouses. Artifact digests and manifest inventories establish integrity, not publisher authentication. No signing key was created or used.

### Integration and release gate

- PR #91 remains open, unmerged, and has no independent review submission.
- PR #86 remains open; this checkpoint is being recorded on its documentation branch.
- PRs #87–#90 remain open; #90 remains draft. Their latest inspected heads each have six successful PR-triggered workflows. No submitted reviews were returned for #86–#91.
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; GitHub branch metadata reports `protected=false`, protection disabled, and the repository rulesets collection is empty.
- No merge, public release, PHI transfer, live EHR write, paid service, paid quantum hardware job, or credential change occurred.

### Next actions

1. Obtain owner-configured main branch protection and independent review/approval.
2. Complete operator-controlled Ed25519 signing with the public-key fingerprint distributed independently.
3. Perform separate clean-host Windows/Linux installation, upgrade, rollback, backup and restoration drills.
4. Continue integration of authentication, evidence ledger, VQE and FHIR/OMOP PRs only after review and exact-head verification.
5. Complete independent privacy/security and intended-use/clinical-safety assessment before any clinical promotion.


## Distribution-security checkpoint — 2026-11-29 07:50 UTC

**Scope:** PR #91 only; TMRDS / QRCE offline research distribution. Main remains unchanged.

### New archive time-of-check/time-of-use correction

The pre-extraction verifier previously hashed an opened archive stream, rewound that same stream, and then parsed/extracted from it. A concurrent process with write access to the archive could modify bytes after the initial SHA-256 check but before or during ZIP member reads. A later rehash detected ordinary mutation after extraction, but the verifier was still consuming bytes from a mutable source during the operation.

The verifier now:

- Opens the archive once with the existing regular-file and no-follow checks where supported.
- Copies the opened stream into a private temporary file beneath the already-resolved output parent while computing SHA-256 over the exact copied bytes.
- Requires the copied byte count to equal the original file's initial fstat size and compares the snapshot digest with the independently supplied expected digest.
- Flushes and fsyncs the snapshot, then performs ZIP inspection and extraction exclusively from that snapshot.
- Rehashes the private snapshot before the atomic no-replace publication.
- Removes the temporary snapshot on success or failure.
- Documents the additional temporary disk-space requirement (up to the configured archive-size limit).

This closes the mutable-source gap: the bytes whose digest is accepted are the same bytes subsequently parsed and extracted. It does not authenticate a publisher, protect a compromised Python/runtime, or replace host-level access controls.

### Test-first evidence and commits

- Test-only commit: 4a59cf3d88a9500d645baddc9713902b7d6fc017.
- Expected-red workflow: QRCE run 46239265199, local-policy job 141272148406; **1 expected regression failure, 89 passed, 4 skipped**. The new test modified the original archive after ZIP inspection; the old implementation consumed the changed source and raised "artifact archive changed during extraction".
- Implementation commit: 17c5cde3fc821492c61bed0b3cbb4fe8493eddb1.
- Documentation commit / final PR #91 head: 34bc1adea983c80c9e3f81c17444b9247bede3ff.
- The regression asserts that the original archive can change after the private snapshot is created while the extracted README still exactly matches the bytes covered by the trusted digest.

### Exact-head CI — 34bc1adea983c80c9e3f81c17444b9247bede3ff

All seven PR-triggered workflows completed successfully; all **15/15 check-runs** concluded success:

- TMRDS CI 46239454209: **676 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Docker/API liveness and focused IBM adapter/job-ledger tests (23 passed, 19 subtests) passed.
- Security and Interoperability 46239454139: success.
- CodeQL 46239454125: success.
- Supply Chain Security 46239454190: success.
- Offline Specialist Workstation 46239454261: success.
- QRCE Offline Workstation 46239454112: success; local policy **90 passed, 4 skipped, 1 warning**; Windows packaging **108 passed, 1 warning**; Linux packaging **108 passed, 1 warning**. Exact-source checkout, wheelhouse verification, package manifest generation, and fresh Python 3.11 offline-install smoke tests passed.
- Synthetic Imaging Tools 46239454115: all four jobs succeeded, including OHIF research build and built-output research-mode verification.

The warnings are non-blocking: the minimal policy/packaging environments report an unknown asyncio_mode pytest option, and the main suite reports the existing Starlette/httpx TestClient deprecation. No new regression was skipped.

### New exact-head distribution artifacts

Both GitHub Actions artifacts were downloaded through the GitHub artifact connector into the execution environment. Their archive digests were independently recomputed, ZIP CRCs validated, and contents inspected:

- Windows x64: artifact 15301960582, **54,490,051 bytes**, SHA-256 f446117681ab6c472a7a9da213f91075ca013e1e88c953aefa4131f000f79c93, expires 2026-12-06T07:47:21Z.
- Linux x86_64: artifact 15301087840, **64,119,513 bytes**, SHA-256 a16c998aa0c28b80b6f7a0e8829b266bb51236b101ad0d0376f4f963763f4d49, expires 2026-12-06T07:46:31Z.

Independent package inspection:
- GitHub artifact metadata digests match locally computed SHA-256 values.
- Both ZIP archives pass CRC validation and contain 50 entries.
- Each DISTRIBUTION-MANIFEST.json inventories 49 files; all 49 file sizes and SHA-256 hashes match the archive bytes.
- Each CycloneDX 1.6 SBOM contains nine wheel components; all nine actual wheel hashes match the SBOM and wheelhouse manifest.
- Both manifests and SBOM metadata identify source commit 34bc1adea983c80c9e3f81c17444b9247bede3ff and the correct platform target (win-x64 / linux-x64).
- Package claims explicitly mark research_only=true, clinical_validation_completed=false, clinical_efficacy_claimed=false, and quantum_advantage_claimed=false.
- Packaged manifest verification returned inventory_verified_not_signed for both archives.

**Signature state:** packages remain unsigned research-preview wheelhouses. No publisher private key was created or used. Artifact digest and inventory verification are integrity checks, not publisher authentication. No standalone native installer or public release was produced.

### Current integration and review state

Fresh GitHub inspection:
- Main remains 47739aa5f66c78b5f8a857aa365bebcf6c29bcad.
- PR #86 head 86cd54b00bbe04d3e6c228808f897f3143321a8f: all 13/13 checks passed.
- PR #87 head 775a34ba03659500fb2f9b14bfadf104fa5fb5e1: all 13/13 checks passed.
- PR #88 head 8cc953b559a669d6a914ad85d443ac7ff504656c: all 13/13 checks passed.
- PR #89 head 18d47e1422e19ec64a713aa2e4b4b8e1c6073113: all 13/13 checks passed.
- PR #90 head 5b535117af0c22377cf7c0a01e3a033037f2bf1b: all 13/13 checks passed; remains draft.
- PR #91 head 34bc1adea983c80c9e3f81c17444b9247bede3ff: all 15/15 checks passed.
- All six PRs remain open and unmerged; review API returned zero submitted reviews for each.
- Main branch metadata still reports protected=false, protection disabled, and no repository rulesets.

No merge, PHI transfer, live EHR write, paid service, paid quantum hardware job, credential change, publisher signing, or public release publication occurred.

### Next actions

1. Obtain independent human reviews and owner-configured main branch protection; passing CI alone does not authorize merge.
2. Complete separate clean-host Windows/Linux offline installation, upgrade, rollback, backup and restoration drills. GitHub-hosted fresh virtual environments are not a physical-host recovery drill.
3. Perform operator-managed Ed25519 signing with a public-key fingerprint distributed through an independent trusted channel.
4. Continue PR integration only after independent review and exact-head verification.
5. Complete independent privacy/security and intended-use/clinical-safety assessments before any clinical promotion.


### Local artifact-download and host-compatibility addendum — 2026-11-29 07:52 UTC

The two exact-head GitHub artifacts were downloaded into the execution container. Local SHA-256 recomputation matched the GitHub artifact metadata for both ZIPs, and the unzip integrity test reported no archive errors. Independent JSON inspection confirmed 50 entries per archive, 49/49 distribution-manifest file hashes and sizes, nine wheelhouse entries, nine SBOM components, exact source commit 34bc1adea983c80c9e3f81c17444b9247bede3ff, and correct win-x64/linux-x64 target metadata. All wheel hashes matched the wheelhouse manifest.

A separate local Linux installation attempt was started in a new virtual environment with PIP_NO_INDEX=1 and --no-index. The execution container has Python 3.13.5, while these wheelhouses intentionally target CPython 3.11; installation correctly refused because no compatible Biopython 1.88 wheel was present for Python 3.13. This is a host/runtime mismatch, not evidence of a broken Python 3.11 package. The container has no Python 3.11 interpreter and no Docker executable, so a matching local Linux 3.11 host/container drill could not be completed here. GitHub-hosted Linux and Windows Python 3.11 packaging jobs did complete their offline installation and reader tests successfully. A separate physical or otherwise independently provisioned Python 3.11 host remains outstanding.


### ZIP central-directory preflight hardening — 2026-11-29 08:50 UTC

PR #91 received a bounded archive-parser resource-exhaustion hardening change. Before constructing `zipfile.ZipFile` (which materializes a `ZipInfo` object for each central-directory entry), `scripts/verify_offline_artifact.py` now reads only the bounded EOCD tail and enforces:

- Classic single-disk EOCD only; multi-disk and ZIP64 EOCD sentinels fail closed.
- Maximum central-directory size: 16 MiB by default.
- Maximum declared entry count: `2 * max_files + 1024`, checked before ZIP parser construction.
- EOCD comment-length, central-directory bounds and leading central-directory signature validation.
- Parsed `ZipInfo` count must equal the EOCD-declared count.
- Existing compressed-size, per-member, aggregate expansion, ratio, path, duplicate, file-type, CRC and atomic no-replace checks remain in force.

This is a bounded-format decision for the current TMRDS GitHub Actions artifacts; it is not a general ZIP64 extractor.

Test-first / correction sequence:
- Test-only commit `e67773003ab2080f1cee7dbdbc898c7a6e7c8500` produced the expected red result in QRCE run `46243924513`: 2 new tests failed, 90 passed, 4 skipped. The first regression showed that the old verifier invoked `ZipFile` before applying its entry-count limit; the second showed the central-directory byte limit was not yet part of the API.
- Implementation began at `a7e562dadb7cc52f6b40c352b081a61e568f75de`; binary-signature correction `daf77705653a96e78ed55cd1e3915a4668f7bf1b); documentation `0ea88b824b3d1a61bcba41b160036d496d4ce46b`.
- Additional EOCD-comment and ZIP64-sentinel regression coverage was added and corrected. Final exact PR head: `71f927ea2d74a3ead540bbda1aa354e609f23a31`.
- Intermediate CI failures exposed and corrected a Python byte-literal fixture issue and the ZIP64 test's paired entry-count sentinel; the final exact head passed all gates.

### Final exact-head evidence — 71f927ea2d74a3ead540bbda1aa354e609f23a31

All seven PR-triggered workflows and all 15 GitHub check-runs completed successfully:

- TMRDS CI run `46244339008`: **680 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Docker build/API liveness and focused IBM adapter/job-ledger tests passed; focused suite **23 passed, 19 subtests passed**.
- Security and Interoperability run `46244338983`: success.
- CodeQL run `46244339005`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security run `46244338998`: success.
- Offline Specialist Workstation run `46244339007`: success.
- QRCE Offline Workstation run `46244338980`: local policy **94 passed, 4 skipped**; Windows packaging **112 passed**; Linux packaging **112 passed**.
- Synthetic Imaging Tools run `46244339017`: MONAI metrics, public documents, synthetic imaging, and OHIF research build all succeeded.

### New exact-head offline artifacts

Both artifacts were downloaded from GitHub Actions into the execution container and independently inspected.

- Linux x86_64 / Python 3.11: artifact `15302778048`, **64,119,871 bytes**, SHA-256 `349c00ca7e9ab8845ee8ed427b49fe52beee97302a572fab9fe1303d478eedd2`, expires `2026-12-06T08:49:20Z`.
- Windows x64 / Python 3.11: artifact `15302749783`, **54,490,421 bytes**, SHA-256 `ed64e912778bc31f2970cea9b1cb2f3296be47551fea828c20117f54f52bd40f`, expires `2026-12-06T08:49:57Z`.

Independent inspection:
- Locally computed ZIP SHA-256 values exactly match GitHub artifact metadata; both ZIP CRC checks passed and each archive contains 50 entries.
- Each package manifest inventories 49 files; all 49 sizes and SHA-256 values independently matched extracted bytes.
- Each CycloneDX 1.6 SBOM contains nine components; all nine wheel SHA-256 values match actual wheelhouse files.
- Both manifests identify exact source commit `71f927ea2d74a3ead540bbda1aa354e609f23a31` and the correct target (`linux-x64` / `win-x64`).
- Both packaged `distribution_signing.py verify-manifest` commands returned `inventory_verified_not_signed`.

**Signature/release state:** both remain unsigned research-preview wheelhouses, not publisher-authenticated releases or standalone native installers. No publisher key was created or used.

### Current integration state

Fresh GitHub inspection:
- Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`, `protected=false`.
- Repository rulesets endpoint returned an empty collection.
- PR #91 remains open and unmerged at `71f927ea2d74a3ead540bbda1aa354e609f23a31`, mergeable=true, with zero submitted independent reviews.
- PR #86 tracker branch was at `b4512f9be31f9da5491d45d4c8f2a8a39ac9078e`; its six workflows completed successfully before this addendum. This tracker update will create a new head and must itself pass fresh checks.
- No merge, PHI transfer, live EHR write, paid service, paid hardware job, credential change, publisher signing, or public release publication occurred.

### Next actions

1. Obtain independent human review and owner-configured branch protection before merging any PR.
2. Complete separate clean-host Windows/Linux Python 3.11 installation, upgrade, rollback, backup and restoration drills.
3. Perform operator-managed Ed25519 signing with the public-key fingerprint distributed through an independent trusted channel.
4. Continue PR integration only after approval and exact-head verification.
5. Complete independent privacy/security and intended-use/clinical-safety assessments before any clinical promotion.
### Forged ZIP EOCD entry-count preflight — 2026-11-29

PR #91 received a follow-up archive-verifier hardening after a targeted review of the pre-parser resource bound. The prior preflight trusted the EOCD-declared entry count when deciding whether the zipfile.ZipFile parser could run. A crafted archive could under-report that count while retaining more central-directory file records. The existing 16 MiB central-directory byte cap bounded the raw input, but the declared-count check did not enforce the intended record-count limit before ZipInfo allocation.

### Test-first evidence

- Regression-test commit: **b156e4cc8a55b118638890c7c11551959d4a2379**.
- A fixture escape correction was committed as **f530bfd0644b8c6376367f423b61b020d3541699**; the first run exposed that test-fixture error, not a product-code failure.
- Corrected red-phase QRCE run **46248983106** failed the two new tests because the existing implementation invoked zipfile.ZipFile before detecting the mismatch/actual record count. The log showed **94 passed, 4 skipped, 2 failed**. The test monkeypatch verified that parser construction was reached unexpectedly.
- Per-entry ZIP64-extra regression commit: **ffcbf6fb8eae89b5f4b56669ea426bc0a5ac69c0**.

### Implementation

- Raw classic central-directory scanner implementation: **9610d05a076d8b72d0d11a65e4259b2a9b4d1399**.
- Binary ZIP-signature correction: **57fccc4d6ed1c51cae57dd2514360f4ea1906c3b**.
- Operator documentation: **04236b1758998c34d43435faf9645fbae161c9e3**.
- Exact PR #91 head: **04236b1758998c34d43435faf9645fbae161c9e3**.

The preflight now scans the bounded raw central directory using the 46-byte classic file-header structure before constructing ZipFile. It validates each record's filename/extra/comment bounds, validates extra-field framing, rejects per-entry ZIP64 sentinels and ZIP64 extra-field ID 0x0001, stops immediately if actual records exceed 2 * max_files + 1024, and requires the actual record count to equal the EOCD declaration. The post-parser count comparison remains as defense in depth. Multi-disk and ZIP64 archives remain intentionally unsupported.

### Exact-head verification — 04236b1758998c34d43435faf9645fbae161c9e3

All seven PR-triggered workflows completed successfully; all **14/14 workflow jobs** passed:

- TMRDS CI run **46249357644**: **683 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**.
- Security and Interoperability **46249357649**: success.
- CodeQL **46249357675**: Python and GitHub Actions analyses succeeded.
- Supply Chain Security **46249357674**: locked dependency audit and dependency review succeeded.
- Offline Specialist Workstation **46249357647**: success.
- QRCE Offline Workstation Real Integrations **46249357653**: local policy **97 passed, 4 skipped, 1 warning**; Linux and Windows packaging jobs succeeded. Both clean offline-install reports returned offline_install_verified_unsigned_preview.
- Synthetic Imaging Tools **46249357659**: synthetic imaging, public documents, MONAI metrics and OHIF research build all succeeded.

### New exact-head artifacts — independently downloaded and inspected

- Windows x64 / Python 3.11: artifact **15305635270**, **54,490,590 bytes**, SHA-256 **7239403dc9a1c39fb995d1e8a61835af7ce42dd7595ee61e90cd372c02a61f28**, expires **2026-12-06T09:51:56Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46249357653/artifacts/15305635270)
- Linux x86_64 / Python 3.11: artifact **15305237761**, **64,120,052 bytes**, SHA-256 **2cf5807c809745cc9d10dcc80c85d97901b8b8309c7c57d6b16a85da5c2c2cdd**, expires **2026-12-06T09:51:16Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46249357653/artifacts/15305237761)

Both artifacts were downloaded into the execution container. Independent SHA-256 values matched GitHub artifact metadata; ZIP CRC checks passed; each archive has 50 entries. Each extracted package manifest inventories 49 files and all 49 file sizes/hashes independently matched. Each CycloneDX 1.6 SBOM has nine components; all nine wheel hashes matched actual wheel bytes on both platforms. Both packaged distribution_signing.py verify-manifest commands returned inventory_verified_not_signed. Both manifests identify exact source commit 04236b1758998c34d43435faf9645fbae161c9e3, correct platform target, research_only=true, and false clinical-validation/efficacy and quantum-advantage claims.

**Signing/release state:** packages remain unsigned CI research-preview wheelhouses, not publisher-authenticated releases or standalone native installers. No publisher private key was created or used.

### Current integration and remaining gates

Main remains 47739aa5f66c78b5f8a857aa365bebcf6c29bcad. PRs #86–#91 remain open and unmerged; review submissions remain absent. Main branch protection and required rulesets are not demonstrated. No merge, PHI transfer, live EHR write, paid service, paid quantum hardware job, credential change, publisher signing, or public release publication occurred.

Next actions remain: obtain independent human review and owner-configured branch protection; complete separate clean-host Windows/Linux installation, upgrade, rollback, backup and restoration drills; perform operator-managed Ed25519 signing with independently distributed trust material; and complete independent privacy/security and intended-use/clinical-safety assessments before any clinical promotion.

### POSIX extraction-parent trust policy — 2026-11-29

PR #91 received an additional fail-closed extraction-path hardening after review of the snapshot/staging publication path. The verifier previously resolved the output parent and used private staging, but did not inspect whether an unrelated local UID could rename entries through a group/world-writable parent or ancestor.

#### Test-first evidence

- Test-only commit **4852cef0c2d932041f4110ecfaa2a31456effe83** added rejection cases for group/world-writable non-sticky output parents and acceptance of a sticky shared parent.
- Test-only commit **b6ed8eb2a7076eefbfcd6bb555081c55619cf461** added a case proving that a private leaf directory does not make a writable ancestor safe.
- Expected red evidence: QRCE run **46251072295** failed the two parent-permission cases; security/interoperability run **46251072291** failed the same regression contract. The subsequent expanded red run **46251389096** failed all three new cases with **98 passed, 4 skipped, 3 failed**. The tests demonstrated that the previous verifier did not reject those replaceable output paths.

#### Implementation and operator documentation

- Helper implementation: **c4d5763fd68cec66cda07cc80f23a9c276427fbc**.
- Validation call site: **74de628aa66e904e1d484b372f66ccbd7603f3ee**.
- Operator documentation: **6f5730c092d36c5aed24d240d184285b28d85be3** (final exact PR #91 head).

On POSIX, the verifier now walks the resolved output parent and every ancestor before creating the archive snapshot or staging directory. It rejects:
- group/world-writable directories without sticky-bit protection;
- sticky-writable directories owned by an unrelated UID; and
- owner-writable ancestors owned by an unrelated UID.

Root-owned or current-effective-UID-owned sticky shared directories (for example, a conventional root-owned `/tmp`) remain supported. The policy is conservative. It does not protect against root, a privileged administrator, or a malicious process running under the same UID. Windows ACLs are not inspected programmatically; operator documentation requires a destination parent ACL restricted to the intended account and trusted administrators.

#### Exact-head verification — `6f5730c092d36c5aed24d240d184285b28d85be3`

All seven PR-triggered workflows and all **15/15 check-runs** completed successfully:
- TMRDS CI **46251542900**: **687 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**.
- Security and Interoperability **46251542866**: success.
- CodeQL **46251542858**: success.
- Supply Chain Security **46251542942**: success.
- Offline Specialist Workstation **46251542910**: success.
- QRCE Offline Workstation Real Integrations **46251542913**: local policy **101 passed, 4 skipped, 1 warning**; Linux packaging **119 passed, 1 warning**; Windows packaging **115 passed, 4 skipped, 1 warning**. Both clean offline-install reports returned `offline_install_verified_unsigned_preview`.
- Synthetic Imaging Tools **46251542879**: MONAI metrics, public documents, synthetic imaging and OHIF research build all succeeded.

#### New exact-head artifacts — downloaded and independently inspected

- Linux x86_64 / Python 3.11: artifact **15305943962**, **64,120,557 bytes**, SHA-256 **a11f9661822a0cf7ecf8625c128a5db0f8a0d61fc2f5fa4ee7df05ba835ec02e**, expires **2026-12-06T10:18:01Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46251542913/artifacts/15305943962)
- Windows x64 / Python 3.11: artifact **15306012467**, **54,491,100 bytes**, SHA-256 **98119578a061e11bca6a87a46bdb90aff28124f38d7f4fd7ebcacffadce53554**, expires **2026-12-06T10:18:50Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46251542913/artifacts/15306012467)

Both artifacts were downloaded into the execution container. Independent SHA-256 recomputation matched GitHub artifact metadata; both ZIP CRC checks passed. Each archive contains 50 entries, with 49 package files inventoried by `DISTRIBUTION-MANIFEST.json`. All 49 manifest file sizes and hashes matched extracted bytes. Each CycloneDX 1.6 SBOM contains nine wheel components; all nine actual wheel hashes matched the wheelhouse manifest and SBOM. Both manifests identify exact source commit `6f5730c092d36c5aed24d240d184285b28d85be3`, the correct platform target, and research-only claims (`clinical_validation_completed=false`, `clinical_efficacy_claimed=false`, `quantum_advantage_claimed=false`). These are unsigned CI research-preview wheelhouses, not publisher-authenticated releases or standalone installers.

#### Current integration and remaining gates

Main remains **47739aa5f66c78b5f8a857aa365bebcf6c29bcad**. PRs **#86–#91** remain open and unmerged. Exact-head checks on PRs #87, #88, #89 and #90 are each **13/13 successful**; PR #91 is **15/15 successful** at the head above. PR #86's prior tracker head `eb603e4dd931a079f2cec38b32041c1969875782` had **13/13 successful** checks before this new checkpoint. Review submissions remain absent for all six PRs.

The main-branch protection read remains HTTP 403 to the connected integration; the repository rulesets endpoint returns an empty collection. No merge or protection bypass was attempted.

No publisher private key was created or used. No PHI transfer, live EHR write, paid service, paid quantum hardware job, credential change, or public release publication occurred.

Next gates: independent human reviews; owner-configured and demonstrable main-branch protection; operator-managed Ed25519 signing with out-of-band public-key fingerprint distribution; separate clean-host upgrade/rollback/backup/restore drills; and independent privacy/security and intended-use/clinical-safety assessment before any clinical promotion.


### Stable-handle package inventory and hard-link rejection — 2026-11-29

A further review of PR #91's Ed25519 distribution inventory found a time-of-check/time-of-use gap: the inventory checked a pathname for symlinks, obtained its size, then reopened the pathname for hashing. A concurrent replacement between those operations could make the inventory hash bytes reached through a different path. Hard-linked package files also allowed an out-of-tree alias to mutate package bytes after inventory creation.

#### Test-first evidence

- Test-only commit: 5fb62dc686a45515d18483efe08afff420965589.
- Added test_inventory_rejects_symlink_swap_between_metadata_check_and_open and POSIX-only test_inventory_rejects_hard_linked_package_files.
- Expected red evidence: TMRDS CI run 46253185692, Security and Interoperability run 46253185702, and QRCE Offline Workstation run 46253185672 failed on the two new cases with DID NOT RAISE DistributionError. The Windows packaging job also failed the symlink-swap case. Existing workflow security, supply-chain and offline-specialist jobs passed.
- This confirmed the prior pathname-based inventory accepted both the injected replacement and a hard-linked package file.

#### Implementation and correction sequence

- Initial descriptor-relative implementation: 050e6041b156dff0bb2c9b830c648735dc4230c4.
- Corrected source-string escaping in the path and SHA validators: 80d4584302c2ec8e9b79d961362de450286e5ea8.
- Captured descriptor-relative capability flags before tests monkeypatch os.stat; the first implementation run showed that monkeypatching changed membership in os.supports_dir_fd, causing a false fail-closed result: 10e6bcb59404af08af7ca4c1377926f04a876cd6.
- Operator documentation and final exact PR #91 head: 83701b28228b00ead56840cf98121f5486a52b21.

POSIX inventory now uses os.fwalk directory descriptors, O_NOFOLLOW, regular-file checks, single-link enforcement, descriptor-relative opens, and before/after fstat identity/metadata comparisons. It rechecks the directory entry after hashing and fails closed if the required descriptor-relative primitives are unavailable. The Windows path rejects visible symlinks/reparse points and hard links, and compares path metadata with opened-handle and post-read metadata. Windows ACLs are not inspected programmatically; operators must restrict the package directory to the release operator and trusted administrators. Same-UID, root and privileged-administrator mutation remains outside the protection claim.

#### Exact-head verification — 83701b28228b00ead56840cf98121f5486a52b21

All seven PR-triggered workflows completed successfully, with **15/15 GitHub check-runs successful**:

- TMRDS CI run **46253727855**: **689 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker build and API liveness passed.
- Security and Interoperability run **46253727783**: **689 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL run **46253727915**: Python and GitHub Actions analyses succeeded.
- Supply Chain Security run **46253727735**: dependency review and locked dependency audit succeeded.
- Offline Specialist Workstation run **46253727703**: success.
- QRCE Offline Workstation Real Integrations run **46253727765**: local policy **101 passed, 4 skipped, 1 warning**; Linux packaging **121 passed, 1 warning**; Windows packaging **116 passed, 5 skipped, 1 warning**. Both offline installation verification steps and package assemblies succeeded.
- Synthetic Imaging Tools run **46253727785**: public-document, synthetic-imaging, MONAI metrics and OHIF research-build jobs all succeeded.

Warnings are the existing pytest/Starlette configuration/deprecation warnings; no check failed.

#### New exact-head artifacts — downloaded and independently inspected

- Linux x86_64 / Python 3.11: artifact **15307156050**, **64,122,498 bytes**, SHA-256 **f7f24bcf7d6fa261518ecdc37d83a0c9a4a60b40dcf3442a5d6b4f0e463a2560**, expires **2026-12-06T10:44:31Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46253727765/artifacts/15307156050)
- Windows x64 / Python 3.11: artifact **15306654815**, **54,493,056 bytes**, SHA-256 **26e84366039abb5b08a1e0b459c482c18bcffc99105aa6313ee431a573a5d14c**, expires **2026-12-06T10:45:19Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46253727765/artifacts/15306654815)

Both artifacts were downloaded into the execution container. Independently recomputed SHA-256 values matched GitHub artifact metadata; ZIP CRC checks passed; each ZIP contains **50 entries**. Each package manifest lists **49 files**; all 49 sizes and SHA-256 values matched extracted bytes. Each CycloneDX SBOM contains **9 wheel components**, and all nine actual wheel hashes matched the SBOM. Both manifests identify exact source commit 83701b28228b00ead56840cf98121f5486a52b21, correct platform target, and research-only claims. Neither package contains a publisher signature; both remain unsigned CI research-preview wheelhouses, not standalone installers or authenticated public releases.

#### Current integration and remaining gates

Main remains **47739aa5f66c78b5f8a857aa365bebcf6c29bcad**. PRs **#86–#91** remain open and unmerged. PR #91 has 15/15 successful exact-head checks. PRs #87, #88, #89 and #90 each retain 13/13 successful checks at their recorded heads. PR #86's preceding tracker head 62c690b087eeb02afdbd213028fe9cfbb9978125 had **13/13 successful** checks before this update. No independent review submissions are recorded for any of the six PRs.

The main branch-protection endpoint remains HTTP 403 to the connected integration; repository rulesets remain an empty collection. No merge or protection bypass was attempted.

No private signing key was created or used. No PHI transfer, live EHR write, paid service, paid quantum hardware job, credential change, or public release publication occurred.

Next gates remain: independent human reviews; owner-configured and demonstrable main-branch protection; operator-managed Ed25519 signing with an independently distributed public-key fingerprint; clean-host upgrade/rollback/backup/restore drills; and independent privacy/security plus intended-use/clinical-safety assessments.


### Key-file pathname replacement hardening — 2026-11-29 11:48 UTC

#### Finding and test-first evidence

A review of PR #91's operator-managed Ed25519 key reader found a time-of-check/time-of-use gap: the code checked the key pathname and its permissions, then used `Path.read_bytes()`, reopening the path. A concurrent replacement after metadata inspection could make the read follow a symlink or observe a different file. The new POSIX regression swaps the key pathname for a symlink immediately after `lstat` returns.

- Test-only commit: `625c1c0f38476c72be1ae19086576b8e7f06ca5a`.
- Expected red evidence: Security and Interoperability run `46258477389`, job `141332470394`; **1 failed, 689 passed, 28 skipped, 16 deselected, 58 subtests passed**. The test failed with DID NOT RAISE, confirming the old reader followed the replacement.
- Initial implementation: `325986aeec3739e8f1ba63753c7e5b2b62de9190`. The injected symlink was rejected; the first test run exposed only an overly narrow expected-error regex. Corrected matcher commit: `4429dab3c79ae89f97a028087930b0ac08892586`.

#### Implementation

`_read_key` now reads through one checked file descriptor. It performs an initial `lstat`, rejects symlinks/reparse points and non-regular files, applies size and private-key link-count/permission checks, opens with `O_NOFOLLOW` where available, compares opened-handle identity/metadata, reads at most `MAX_KEY_BYTES`, checks descriptor metadata after reading, and rechecks that the pathname still identifies the same file. Private-key link-count and POSIX owner-only permission checks are repeated against the opened handle. The operator guide records that Windows ACL enforcement remains an operator responsibility and that same-user/privileged-administrator interference is outside the protection claim.

- Implementation commit: `325986aeec3739e8f1ba63753c7e5b2b62de9190`.
- Test assertion correction: `4429dab3c79ae89f97a028087930b0ac08892586`.
- Operator documentation commit: `a661259d6c4ead37b2be8dc3eba7899ccde779e2` (new PR #91 head; its own fresh CI is running at this checkpoint).

#### Exact-head verification — `4429dab3c79ae89f97a028087930b0ac08892586`

All seven PR-triggered workflows completed successfully with **15/15 check-runs successful**:

- TMRDS CI `46258665320`: **690 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker build/API liveness passed.
- Security and Interoperability `46258665301`: **690 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL `46258665378`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46258665297`: dependency review and locked dependency audit succeeded.
- Offline Specialist Workstation `46258665298`: success.
- QRCE Offline Workstation Real Integrations `46258665330`: local policy **122 passed, 1 warning**; Linux packaging **122 passed, 1 warning**; Windows packaging **116 passed, 6 skipped, 1 warning**. Both no-index installation and synthetic-reader smoke tests returned `offline_install_verified_unsigned_preview`.
- Synthetic Imaging Tools `46258665322`: synthetic imaging, public documents, MONAI metrics and OHIF research build all succeeded.

#### New artifacts at exact source head `4429dab3c79ae89f97a028087930b0ac08892586`

Both GitHub Actions artifacts were downloaded into the execution environment and independently inspected. SHA-256 values matched GitHub artifact metadata; ZIP CRC checks passed; all 49 manifest entries and their file sizes/hashes matched extracted bytes; each CycloneDX SBOM contained nine wheel components.

- Linux x86_64 / Python 3.11: artifact **15309630451**, **64,122,831 bytes**, SHA-256 **e4a95523779046e89ce70cc9abf9b640bdc3c1527df5baa5e63ae2207dd7fdc4**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46258665330/artifacts/15309630451)
- Windows x64 / Python 3.11: artifact **15308852416**, **54,493,386 bytes**, SHA-256 **52d11b35c6726c09c475d7ab2c8a94962da26ad19908f6c1095dec8dc690b0ab**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46258665330/artifacts/15308852416)

Each archive has 50 entries (49 inventoried package files plus the manifest). The extracted package CLI returned `inventory_verified_not_signed` on both packages. An independent local Python 3.13.5 descriptor-race exercise against the packaged Linux verifier rejected the injected symlink swap. This local exercise is not a Python 3.11 clean-host installation; hosted Windows/Linux Python 3.11 jobs are the platform installation evidence.

#### Integration and release gates

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. PRs #86–#91 remain open and unmerged; no independent reviews have been submitted. Main reports `protected=false`; repository rulesets are empty. No merge or protection bypass was attempted. PR #91's new documentation head `a661259d6c4ead37b2be8dc3eba7899ccde779e2` must pass its own exact-head checks before it is marked verified.

Both packages remain unsigned CI research-preview wheelhouses, not publisher-authenticated releases or standalone installers. No private key was created or used; no PHI transfer, live EHR write, paid service/hardware job, credential change, or public release publication occurred. Remaining gates: independent human reviews, owner-configured main protection, operator-controlled Ed25519 signing with out-of-band fingerprint distribution, clean-host upgrade/rollback/backup/restore drills, and independent privacy/security and intended-use/clinical-safety assessment.


### Final documentation-head verification and rebuilt artifacts — 2026-11-29 11:56 UTC

PR #91 documentation commit `a661259d6c4ead37b2be8dc3eba7899ccde779e2` completed all **15/15 exact-head check-runs**. The operator guide now documents checked-descriptor key reads, POSIX no-follow behavior, file-identity/metadata checks, private-key hard-link/permission revalidation, and the Windows ACL/same-user limitations.

Workflow results on the exact documentation head:
- TMRDS CI `46259032450`: **690 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; focused IBM adapter/job-ledger tests **23 passed, 19 subtests passed**; Docker/API liveness passed.
- Security and Interoperability `46259032423`: **690 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL `46259032400`: Python and GitHub Actions analyses passed.
- Supply Chain Security `46259032516`: dependency review and locked dependency audit passed.
- Offline Specialist Workstation `46259032394`: passed.
- QRCE Offline Workstation Real Integrations `46259032422`: local policy **101 passed, 4 skipped**; Linux packaging **122 passed**; Windows packaging **116 passed, 6 skipped**. Both Python 3.11 no-index installation and synthetic-reader checks returned `offline_install_verified_unsigned_preview`.
- Synthetic Imaging Tools `46259032437`: synthetic imaging, public documents, MONAI metrics, and OHIF research build all passed.

#### Final exact-head distribution artifacts — source `a661259d6c4ead37b2be8dc3eba7899ccde779e2`

Both newly built artifacts were downloaded into the execution environment. Their computed SHA-256 values matched GitHub artifact metadata; ZIP CRC checks passed; each archive has 50 entries; each manifest contains 49 files and every size/hash matched the extracted bytes; each CycloneDX SBOM contains nine wheel components. The packaged verifier returned `inventory_verified_not_signed` on both packages.

- Linux x86_64 / Python 3.11: artifact **15309665383**, **64,123,032 bytes**, SHA-256 **cd1d155dddebdaf68b4f35b69d058c59316d901bde0ab5fa3e86a33e5da605ad**, expires **2026-12-06T11:49:20Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46259032422/artifacts/15309665383)
- Windows x64 / Python 3.11: artifact **15308543233**, **54,493,585 bytes**, SHA-256 **77db9d471c9110593ab21963ad2a65f2def39e2ec710c4cd9f67dbd00a224e5e**, expires **2026-12-06T11:49:46Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46259032422/artifacts/15308543233)

Both manifests identify the exact documentation source commit `a661259d6c4ead37b2be8dc3eba7899ccde779e2`, correct platform target, and research-only declarations. These remain unsigned CI research-preview wheelhouses, not publisher-authenticated releases or standalone installers. No private key was created or used.

The prior tracker head `3f9e41b702cb52dc3fcbeced01502081e4169580` passed **13/13** checks, including its OHIF research build. This appended checkpoint is a new tracker commit and must complete its own exact-head checks before it is called verified.

### Checked metadata JSON reads — 2026-11-29 12:50 UTC

PR #91 now closes a separate pathname-replacement window in the distribution manifest and signature-envelope reader. The prior `_load_json_file` checked a pathname and then reopened it with `Path.read_text()`. The new bounded reader opens once, rejects symlinks/reparse points, non-regular files, hard links and oversized metadata, compares device/inode/type/link-count/size/mtime/ctime before and after the read, and rechecks the path identity. POSIX requires `O_NOFOLLOW`; Windows uses opened-handle and post-read identity checks, with ACL enforcement still assigned to the operator.

Signature verification now loads the manifest once and uses the same parsed manifest object for inventory validation and Ed25519 verification. Signing also validates the private-key location before inventory validation, preserving the existing rule that a key inside the package is rejected before unrelated package-inventory errors.

Test-first and implementation sequence:
- `f3185591093e4f52a8eced6854cdfed69d3ec099` — added manifest/signature symlink-swap and hard-link regression tests.
- Red-phase TMRDS CI run `46263798052`: **692 passed, 28 skipped, 16 deselected, 1 failed, 58 subtests passed**. The signature-envelope symlink replacement was accepted by the old pathname reader, so the new regression failed as expected.
- `779ce0e7a205bd6c74f4d9a6358150f0d17c8ef6` — checked-descriptor metadata reader, single-manifest-object verification, and operator documentation. Its first CI run exposed an ordering regression in the pre-existing private-key-outside-package test; the key-location check had to remain before package inventory validation.
- `9f9ddacd2feb758956fbfb71bb5b31ff7c357595` — restored that validation order. This is the current PR #91 head.

Exact-head CI on `9f9ddacd2feb758956fbfb71bb5b31ff7c357595`: **15/15 check-runs successful** across all seven workflows. TMRDS CI run `46264209073`: **693 passed, 28 skipped, 16 deselected, 1 warning, 58 subtests passed**. QRCE offline run `46264209100`: local policy **101 passed, 4 skipped**; Windows packaging **116 passed, 9 skipped**; Linux packaging **125 passed**. Both Python 3.11 no-index clean-install checks returned `offline_install_verified_unsigned_preview`. Security/interoperability, CodeQL, supply-chain audit, offline specialist workstation, synthetic imaging, MONAI metrics, public documents and OHIF research build all succeeded.

#### New exact-head distribution artifacts — source `9f9ddacd2feb758956fbfb71bb5b31ff7c357595`

Both artifacts were downloaded and independently inspected in the execution environment. Their computed ZIP SHA-256 values match GitHub artifact metadata; CRC checks pass; each archive contains 50 entries; all 49 manifest inventory entries match their actual file sizes and hashes; and all nine CycloneDX wheel-component hashes match the actual wheel bytes.

- Windows x64 / Python 3.11: artifact **15311054210**, **54,494,043 bytes**, SHA-256 **5121d09c22058557a8dbb5b6fd1f6792f18cdba144394ba4c17894ed99ad3577**, expires **2026-12-06T12:50:18Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46264209100/artifacts/15311054210)
- Linux x86_64 / Python 3.11: artifact **15310994244**, **64,123,487 bytes**, SHA-256 **909e7bcd21349ad3249a0c90945208c8b0b7ddec46981c26200de1909b9f6069**, expires **2026-12-06T12:49:31Z**. [Artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46264209100/artifacts/15310994244)

Both manifests identify the exact source commit and correct platform target. Claims remain `research_only=true`, `clinical_validation_completed=false`, `clinical_efficacy_claimed=false`, and `quantum_advantage_claimed=false`. Both are unsigned CI research-preview wheelhouses, not publisher-authenticated releases or standalone installers. No private key was created or used.

#### Current integration gate

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. PRs #86–#91 remain open and unmerged. The latest inspection found zero submitted independent reviews across all six PRs. Main reports `protected=false`; the repository rulesets collection is empty. No merge or protection bypass was attempted. The tracker commit appended in this section must pass its own exact-head CI before this checkpoint is marked verified.

No PHI transfer, live EHR write, paid service/hardware job, credential change, or public release publication occurred.



## Latest engineering run — 2026-11-29 13:49 UTC

### Distribution package-root replacement hardening

A test-first regression found that `create_manifest()` validated the package-root pathname and then passed that pathname to `os.fwalk`. A concurrent rename/replacement with another real directory could redirect inventory and metadata creation to the replacement directory. This is distinct from the earlier symlink and per-file replacement checks.

- Regression test commit: `c446e63bfaa8b4d0969cf61f4fee53111d64a744`.
- The test-only head failed as expected on both TMRDS CI run `46268374452` and Security/Interoperability run `46268374447`: `test_inventory_rejects_package_root_replacement_during_walk` reported `DID NOT RAISE DistributionError`; each suite had 693 passing tests and one expected regression failure.
- Implementation commit: `ff6ba062a8670a80c2fb6e019a343d58c0b80180`.
- Documentation commit and final exact PR #91 head: `f9963e1a46948d7cf1d2920cf7e03b624e02734b`.

On POSIX, package operations now open the canonical parent path component-by-component with `O_NOFOLLOW | O_DIRECTORY`, pin the package root by a directory descriptor, walk using `os.fwalk(".", dir_fd=root_fd)`, read manifest/signature metadata relative to the pinned root, and create new metadata with descriptor-relative exclusive/no-follow opens. The path is re-opened without following links and compared with the pinned directory identity before inventory completion and after package operations. A path replacement cannot redirect POSIX inventory or metadata writes to a different directory; operations fail if the supplied path no longer names the pinned root. Windows remains path-based with before/after directory identity checks and operator ACL requirements; it does not claim equivalent directory-relative kernel-handle protection.

### Final exact-head verification — `f9963e1a46948d7cf1d2920cf7e03b624e02734b`

All seven PR-triggered workflows completed successfully on the exact final head:

- TMRDS CI `46269085500`: **694 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; focused IBM adapter/job-ledger tests **23 passed, 19 subtests passed**; Docker build and API liveness passed.
- Security and Interoperability `46269085514`: **694 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL `46269085506`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46269085516`: dependency review and locked dependency audits succeeded.
- Offline Specialist Workstation `46269085503`: passed.
- QRCE Offline Workstation Real Integrations `46269085510`: local policy passed; Windows packaging **116 passed, 10 skipped**; Linux packaging **126 passed**. Both offline installation checks succeeded.
- Synthetic Imaging Tools `46269085512`: synthetic imaging, public documents, MONAI metrics and OHIF research build all passed.

### New exact-head artifacts — downloaded and independently inspected

GitHub artifact metadata and downloaded ZIP bytes matched exactly:

| Platform | Artifact ID | Bytes | SHA-256 | Expires |
|---|---:|---:|---|---|
| Windows x64 / Python 3.11 | `15312923816` | 54,495,938 | `67338b7e222334fc1c79fcc32157f1fd1318daffd53af90afa7d0f4e64c19826` | 2026-12-06 13:47:05 UTC |
| Linux x86_64 / Python 3.11 | `15312834264` | 64,125,383 | `6ee14569acd726e80a9c4d7ae04bf7f3aefe2f8176c207d5999989fd0211a290` | 2026-12-06 13:45:46 UTC |

- [Windows artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46269085510/artifacts/15312923816)
- [Linux artifact](https://github.com/ATphobia22/TMRDS/actions/runs/46269085510/artifacts/15312834264)

Both ZIPs were downloaded through the GitHub artifact endpoint into the execution container. Independent checks: GitHub digest match, ZIP CRC, 50 archive entries, all 49 manifest inventory records (sizes and SHA-256), correct source commit and platform target, nine CycloneDX 1.6 components, and all nine SBOM wheel hashes matched to actual wheel bytes. The packaged `distribution_signing.py verify-manifest` command exited 0 for both and returned `inventory_verified_not_signed`. The manifest keeps `research_only=true`, `clinical_validation_completed=false`, `clinical_efficacy_claimed=false`, and `quantum_advantage_claimed=false`.

These remain unsigned CI research-preview wheelhouses, not standalone native installers or publisher-authenticated releases. The GitHub artifact digest is an integrity check, not publisher authentication. No private signing key was generated or used.

### Repository and merge gate

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`. PRs #86–#91 remain open; current PR #91 head is `f9963e1a46948d7cf1d2920cf7e03b624e02734b`. Review APIs still return no independent review submissions for PRs #86–#91. Main remains unprotected; issue #28 is open and requires a repository administrator to configure branch rules. Issue #27 remains open for independent privacy/security/clinical-safety and intended-use evidence. No PR was merged.

### Next bounded actions

1. Obtain independent review and owner-configured branch protections before any merge.
2. Continue clean-host install, upgrade, rollback and backup/restore validation on independently provisioned Windows/Linux hosts.
3. Complete operator-controlled Ed25519 signing and independent public-key fingerprint distribution without generating or changing credentials in automation.
4. Audit the Windows path-based root identity and ACL boundary separately; do not claim POSIX descriptor-relative equivalence.
5. Continue PR #87–#90 review and compatibility integration only after human approvals.


## Latest engineering run — 2026-11-29 15:15 UTC

### PR #89 recovery feature: encrypted evidence-ledger backup/restore

The current open PR #89 was re-inspected after the prior run. Its test-first commit `a6e5d15e812ee719b25c316cc6590b22c8a0e16a` added synthetic encrypted-backup/restore contracts but omitted the imported implementation module. Exact-head TMRDS CI run `46275932494` and Security/Interoperability run `46275932420` failed test collection with `ModuleNotFoundError: engines.evidence_ledger_backup`. This was treated as a real blocker, not a successful run.

Implemented and documented the missing local-only recovery module:

- `963c016ca15f1e98064c2b067961df76f92266dc`: add `engines/evidence_ledger_backup.py`.
- `7e61a99313a3ee7400556b3529fedcdb151daa1c`: correct the backup post-write exception path so controlled verification failures are re-raised without an undefined name.
- `c6aa1dd27b83201216e2a79ba4051da246de4637`: document format, operator passphrase handling, safety limits, and restore semantics in `docs/EVIDENCE_LEDGER_FORMAT.md`.

Format `TMRDS-ELB1` uses AES-256-GCM, PBKDF2-HMAC-SHA256 (600,000 iterations), a random 128-bit salt, 96-bit nonce, authenticated header, and 64 MiB plaintext cap. Backup verifies the captured ledger bytes with the canonical EvidenceLedger verifier before encryption. Restore authenticates/decrypts before creating a new destination, verifies the ledger chain, refuses overwrite, and re-reads/re-verifies the restored bytes and chain head. Network paths, symlinks/reparse points, hard links, non-regular files, and symlinked parent components are rejected. POSIX uses descriptor-relative no-follow operations; Windows uses path/handle identity checks and operator-managed NTFS ACLs.

The module is deliberately limited to the generic operational evidence ledger. It does not inspect or classify patient data, does not provide a full workstation backup, does not sign the archive with a publisher key, and does not establish disaster-recovery RPO/RTO. Results explicitly keep `patient_data_presence_assessed=false` and `publisher_signature_verified=false`. No PHI is permitted in the generic ledger.

### Exact-head PR #89 validation — `c6aa1dd27b83201216e2a79ba4051da246de4637`

All six PR-triggered workflows completed successfully:

- TMRDS CI `46277001279`: **613 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**; focused IBM adapter/job-ledger tests **23 passed, 19 subtests passed**; Docker build/API liveness, compilation, route/auth inventory and secret scan passed.
- Security and Interoperability `46277001317`: **613 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**.
- CodeQL `46277001407`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security `46277001311`: dependency review succeeded; pip-audit reported no known vulnerabilities in either pinned lock.
- QRCE Offline Workstation `46277001307`: local policy **15 passed, 4 skipped**; Windows packaging **19 passed**.
- Synthetic Imaging Tools `46277001413`: synthetic imaging, public documents, MONAI metrics, and OHIF research build succeeded.

The backup test module executed in the Ubuntu Python 3.11 full-suite jobs. The Windows packaging job does not yet execute `tests/test_evidence_ledger_backup.py`; direct Windows backup/restore contract coverage remains open. No local test execution is claimed.

PR #89 was updated with the implementation, limitations, test-first failure evidence, and exact-head CI results. It remains open and unmerged pending independent review and repository-owner branch protection.

### Current repository state

- Main: `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`; `protected=false`; branch protection read remains inaccessible to the connected integration and the rulesets collection is empty.
- PR #86 tracker: `f5d116f47e847c56915b3a46ce5a5295a1a80208` before this tracker update.
- PR #87 auth scopes: `775a34ba03659500fb2f9b14bfadf104fa5fb5e1`.
- PR #88 local VQE: `8cc953b559a669d6a914ad85d443ac7ff504656c`.
- PR #89 evidence ledger/recovery: `c6aa1dd27b83201216e2a79ba4051da246de4637`.
- PR #90 FHIR/OMOP: `5b535117af0c22377cf7c0a01e3a033037f2bf1b` (draft).
- PR #91 distribution security: `f9963e1a46948d7cf1d2920cf7e03b624e02734b`.
- PRs #86–#91 remain open; no independent reviews have been submitted. No merge or protection bypass was attempted.

### Next bounded actions

1. Add direct Windows Python 3.11 tests for the evidence-ledger backup/restore module; package its cryptography dependency only if the offline workstation actually exposes this feature.
2. Provide a safe interactive local CLI (passphrase prompt, never command-line/environment plaintext) if operator usability requires it.
3. Design a separate allowlisted workstation-state backup/restore format; do not expand the ledger-only archive into a general patient-data backup.
4. Add synthetic upgrade/rollback and backup-restore drills, including evidence-ledger head comparison.
5. Obtain independent PR reviews and repository-owner branch protections before any merge.


## Latest engineering run — 2026-11-29 15:55 UTC

### PR #89 — interactive encrypted evidence-ledger recovery CLI

Current exact PR #89 head: `d7f0fba0b259bb1f9161518122036aa4a54922f1`.

Added a source-checkout recovery command and direct Windows Python 3.11 regression coverage:

- `c7e8fe17c62bce889f598761eaa228ef377edf26`: add `scripts/evidence_ledger_recovery.py` with backup/restore subcommands.
- `b76a025ba2521e9ad66bba3d2272ccf331a6acb4`: initial synthetic CLI regression tests.
- `f0411a29b1d1843f3357c29c6370f2cb46865b40`: add the Windows recovery job to the existing PR-triggered CI workflow and isolate its test dependencies.
- `f76e5749f61791d6bc65ff0546a22523a596ed98`: fail closed on getpass echo fallback.
- `9f35ebcf36f7ee310743f39daecf825a1e0925d3`: cover echo fallback.
- `52101f3e3704a194f82edf8c230315656478ba30`: prevent argparse from echoing unknown argument values.
- `781b860b9d06fe0aa46632e2f3207491027f3f1e`: cover non-echoing argument errors.
- `77e879ddcf76fd5befb117329d878c4fba3ffce9` and `dc819d41ae12d5de595654ecf540f3f9e6df83eb`: reject unavailable protected terminal input and add its regression.
- `d7f0fba0b259bb1f9161518122036aa4a54922f1`: final pinned Windows test dependency update.

The CLI reads secrets through `getpass` only, confirms a backup passphrase, rejects echo fallback and unavailable terminal input, does not accept plaintext secrets in arguments or environment variables, and suppresses unknown argument values from parser errors. It prints only a non-secret JSON verification report.

### Exact-head PR #89 CI evidence — `d7f0fba0b259bb1f9161518122036aa4a54922f1`

- TMRDS CI run `46280655844`: **621 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker build, API liveness, compile, dependency-lock, workflow-security and secret-pattern checks passed.
- Windows recovery job in the same run: **21 passed** on Windows x64 / Python 3.11; CLI help entry point succeeded. One pytest-asyncio deprecation warning remains because `asyncio_default_fixture_loop_scope` is not explicitly configured.
- Security and Interoperability run `46280655929`: success.
- Supply Chain Security run `46280655966`: success.
- CodeQL run `46280655938`: success.
- QRCE Offline Workstation run `46280655968`: success; local policy **15 passed, 4 skipped**, Windows wheelhouse packaging succeeded.
- Synthetic Imaging Tools run `46280655941`: **success**; OHIF research build succeeded, MONAI metrics **12 passed / 2 skipped**, synthetic imaging **9 passed / 2 skipped**, and public documents **3 passed**. All six PR-triggered workflows and all **14/14 exact-head check-runs** passed on this PR #89 head.

### Offline distribution boundary

The QRCE workflow produced artifact `15317429717` (50,419,049 bytes; GitHub metadata digest `sha256:c945e1cebcf74daf021408147bb4813bf1fbaaabb810d9977ad70f4a1114d65d`; expiration 2026-12-06 15:53:09 UTC). This is the existing Windows offline workstation wheelhouse. It was not independently downloaded or inspected in this run.

The PR #89 branch's current legacy packaging workflow does **not** copy `engines/evidence_ledger.py`, `engines/evidence_ledger_backup.py`, or `scripts/evidence_ledger_recovery.py` into that artifact. It is not a backup-enabled package. The CLI remains source-checkout-only until the PR #91 distribution allowlist and offline dependency profile are integrated with the evidence-ledger implementation. PR #91 already has a pinned cryptography wheel in its offline requirements; the branch integration remains outstanding.

### Repository and merge gate

Main remains `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`, with `protected=false`; the rulesets collection is empty and the branch-protection endpoint returns HTTP 403 to the connected integration. PRs #86–#91 remain open. Review submissions remain empty for all six PRs. No merge or bypass was attempted.

### Next bounded actions

1. Wait for and record the remaining Synthetic Imaging Tools jobs on exact PR #89 head.
2. Integrate the evidence-ledger module, encrypted backup module and CLI into the PR #91 allowlisted Windows/Linux package; ensure the offline dependency lock includes cryptography and the full-package manifest/SBOM cover the new files.
3. Run clean Windows/Linux Python 3.11 offline installation and backup/restore smoke tests; independently download and verify the resulting artifacts before calling them backup-enabled.
4. Review the backup verifier's temporary plaintext-file roundtrip and consider an in-memory canonical ledger verifier to avoid writing captured ledger bytes to the system temporary directory.
5. Keep full workstation-state backup, upgrade/rollback, recovery-point objectives, NTFS ACL validation, independent review, protected-main configuration, publisher signing and clinical/privacy promotion gates separate and explicitly incomplete.



## Latest engineering run — 2026-11-29 16:47 UTC

### PR #89 — eliminate temporary plaintext staging during ledger verification

Exact PR #89 head: `6900314e14fd764c6338a50e1a7eb76f99d65d92`.

The encrypted ledger backup implementation previously wrote the captured plaintext ledger bytes to a private temporary directory solely to invoke `EvidenceLedger.verify()`. Although the temporary directory used restrictive file creation, this introduced an unnecessary second plaintext copy and extra filesystem surface during backup/restore.

Implemented a shared in-memory parser and routed backup/restore verification through it:

- Test-first commit: `5ee8d6f64c9fe9960bdaa7ca6bad98dcaf3bd723`. Added regression contracts requiring backup/restore to succeed while `tempfile.TemporaryDirectory` is prohibited, requiring byte-verifier equivalence with file verification, and rejecting non-bytes input. The test-first commit preceded implementation; no standalone red-phase CI run was captured for that intermediate branch head.
- Ledger parser refactor: `77fd074aa38db33c6de8a78b28b5c6caecb576ab`.
- JSONL newline-validation correction: `12e2aafa0dcd1042bcf1ffc77beec761549b44d7`.
- Backup/restore now uses `EvidenceLedger.verify_bytes()` without temporary plaintext files: `f7e300a82da1ae4bad2caf50b7d35890bdbb8f39`.
- Strengthened regression to prove byte verification performs no path reads: `c149c6b2f7f32fc4d7d203164ea63a8376d14df0`.
- Updated `docs/EVIDENCE_LEDGER_FORMAT.md` to describe the in-memory verification contract and removed the prior temporary-directory claim: final head `6900314e14fd764c6338a50e1a7eb76f99d65d92`.

`EvidenceLedger.verify_bytes(raw)` applies the canonical v1/v2 JSONL parser to an immutable `bytes` snapshot. It performs no path reads, directory creation, lock-file creation, or temporary-file I/O. The file-backed `verify()` path reads the file under the existing ledger lock and delegates to the same parser, preserving one canonical validation implementation. Backup and restore still use the bounded checked-descriptor reader/writer and verify the exact captured/restored bytes.

### Exact-head hosted verification — PR #89 head `6900314e14fd764c6338a50e1a7eb76f99d65d92`

All six PR-triggered workflow runs and all 13 workflow jobs completed successfully:

- TMRDS CI run `46285589407`: **626 passed, 28 skipped, 16 deselected, 58 subtests passed, 1 warning**. Focused IBM Quantum adapter/job-ledger tests: **23 passed, 19 subtests passed**. Docker Compose config, Docker image build, API liveness, Python compilation, route/auth inventory, workflow-action permission check and secret-pattern scan passed.
- Windows evidence-ledger recovery job in the same CI run: **26 passed** on Windows x64 / Python 3.11; CLI help entry point succeeded. The existing pytest-asyncio fixture-loop-scope deprecation warning remains.
- Security and Interoperability run `46285589403`: success.
- CodeQL run `46285589408`: Python and GitHub Actions analyses succeeded.
- Supply Chain Security run `46285589460`: dependency review succeeded; `pip-audit` found no known vulnerabilities in either pinned test or runtime lock. The auditor emitted its advisory that `--no-deps` is supported but full dependency hash pinning is encouraged.
- QRCE Offline Workstation Real Integrations run `46285589468`: local policy **15 passed, 4 skipped**; Windows wheelhouse packaging **19 passed**. The packaging job's existing pytest configuration emits an unknown `asyncio_mode` warning.
- Synthetic Imaging Tools run `46285589419`: public-document tests **3 passed**; synthetic imaging **9 passed, 2 skipped**; MONAI metrics **12 passed, 2 skipped**; OHIF research build and research-mode assertion succeeded. OHIF emitted existing peer-dependency and bundle/entrypoint-size warnings; browser rendering was not tested.

The 13 successful jobs are: TMRDS CI (2), Security and Interoperability (1), CodeQL (2), Supply Chain Security (2), QRCE Offline Workstation (2), and Synthetic Imaging Tools (4). No local test execution is claimed; all results are from GitHub Actions on the exact PR head.

### Distribution boundary

The QRCE workflow generated Windows wheelhouse artifact `15319712550` (50,419,049 bytes). This is the existing offline workstation package, not a backup-enabled distribution. PR #89's workflow/assembler does not include the new evidence-ledger modules or recovery CLI in its offline package allowlist; the artifact was not downloaded or independently inspected during this run. Do not claim that offline users can run the recovery CLI from the current wheelhouse.

PR #91's Ed25519 distribution branch remains separate at exact head `f9963e1a46948d7cf1d2920cf7e03b624e02734b`. Integrating PR #89's ledger modules/CLI into that package requires an explicit branch integration, dependency closure, package inventory/SBOM coverage, and clean Windows/Linux offline backup/restore tests. This remains the next distribution task.

### Current repository and merge gate

- Main: `47739aa5f66c78b5f8a857aa365bebcf6c29bcad`.
- PR #89: `6900314e14fd764c6338a50e1a7eb76f99d65d92`, six workflow runs / 13 jobs successful.
- PR #91: `f9963e1a46948d7cf1d2920cf7e03b624e02734b`, previously verified seven workflow runs; unsigned Windows/Linux wheelhouse previews only.
- PR #86 tracker prior head: `1aaf12cec95d4d0f9d2abd48b2a57b9cbf499199`; this appended tracker update requires its own exact-head checks.
- PRs #86–#91 remain open. No independent PR review submissions were found. Main remains unprotected; the repository rulesets collection is empty and the connected integration's branch-protection read is unavailable. No merge or protection bypass was attempted.

### Next bounded actions

1. Integrate the evidence-ledger source, backup module, and interactive CLI into the PR #91 Windows/Linux package allowlist without silently merging unrelated PRs.
2. Include the exact cryptography dependency in the sealed wheelhouse and verify all new source files, tests, and runtime dependencies in the package manifest/SBOM.
3. Add clean Windows/Linux no-index install and synthetic backup/restore smoke tests to the package workflow; download and independently inspect both resulting artifacts.
4. Continue full workstation backup/restore and upgrade/rollback as separate versioned features; the current backup remains operational-ledger-only.
5. Obtain independent reviews and administrator-configured main branch protections before any merge or release.
