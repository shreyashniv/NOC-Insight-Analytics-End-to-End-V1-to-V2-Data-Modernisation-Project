# Evidence index

This is the repository's human navigation contract. It points to evidence that exists for an identified boundary; it does not convert documentation, examples, missing inputs, or planned work into proof.

## Start with the reviewer question

| Reviewer question | Open first | Then confirm |
|---|---|---|
| Is this bundled release internally valid? | [Release verification summary](../artifacts/release/verification/verification_summary.json) | Every required command is `PASS`, with a matching log and hash |
| What actually ran? | [V1 manifest](../artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json), [V2 manifest](../artifacts/runs/v2/v2-release-20260819-008/manifest.json), and [comparison manifest](../artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) | The run IDs, source identity, status, and `SHA256SUMS` boundary agree |
| Why was V2 publication allowed? | [DQ results](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json) | DQ summary, row reconciliation, and warehouse validation all support the same V2 identity |
| What proves V1-to-V2 alignment? | [Current comparison package](../artifacts/comparisons/cmp-b0628ba8e08ebee1/) | PAR results and the comparison manifest name the exact V1 and V2 runs |
| What can I review visually? | [Release dashboard](../artifacts/release/dashboard/index.html) and [diagram gallery](diagrams/gallery.md) | Screenshot and render manifests bind visuals to their stated source; visuals do not replace runtime evidence |
| Where is the complete log map? | [Human log guide](../logs/README.md) and [machine log index](../logs/LOG_INDEX.csv) | Each current path has a unique index ID and a narrow `authoritative_for` claim |
| What is designed but not implemented? | [Power BI build pack](../V2_modernisation_analytics/bi/) and [known gaps](v1-v2/known-gaps.md) | PBIX, Power BI screenshots, production telemetry, and real-time operation remain explicit non-claims |

## Evidence trust ladder

Read evidence from strongest to weakest for the claim being assessed:

1. **Runtime and release evidence** — identified manifests, checksums, logs, DQ results, reconciliation, and verification output prove only the bounded run or release they name.
2. **Governed contracts and decisions** — schemas, mappings, policies, ADRs, and registers explain intended meaning and approved change; they do not prove execution.
3. **Documentation and presentation** — diagrams, galleries, and screenshots improve reviewability; their manifests prove file identity, not production operation.
4. **Planned, absent, blocked, and sample material** — these are deliberate non-claims and must never be promoted as implementation or runtime evidence.

## Current committed release

| Boundary | Current identity | Status source |
|---|---|---|
| V1 declared/reconstructed baseline | `v1-cfee4c8526de45b0` | [V1 manifest](../artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) |
| V2 modernisation run | `v2-release-20260819-008` | [V2 manifest](../artifacts/runs/v2/v2-release-20260819-008/manifest.json) |
| Independent comparison | `cmp-b0628ba8e08ebee1` | [Comparison manifest](../artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) |
| Release verification | Current bundled release | [Verification summary](../artifacts/release/verification/verification_summary.json) |

For a concise reviewer route, open the [human-readable log and evidence guide](../logs/README.md) or its [machine-readable index](../logs/LOG_INDEX.csv).

## Fast visual navigation

- [Open the comparison-aware eight-screen HTML dashboard](../artifacts/release/dashboard/index.html).
- [Browse all eight HTML dashboard screenshots](../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md).
- [Review the screenshot provenance manifest](../artifacts/release/screenshot_manifest.json).
- [Browse the rendered diagram gallery](diagrams/gallery.md).
- [Review the eleven source-controlled Mermaid diagrams](diagrams/README.md).

The dashboard screenshots are captures of the local static HTML dashboard. They are not Power BI screenshots. The Power BI folder remains a `STATIC_BUILD_SPECIFICATION`; a genuine PBIX and PBIX-bound screenshots are absent until the documented desktop build, refresh, and reconciliation gates pass.

## Evidence catalogue

| Evidence area | Exact current path | Class/status | Producer | Required identity | Release condition |
|---|---|---|---|---|---|
| Repository integrity | [repository_integrity.json](../artifacts/validation/repository_integrity.json) | `CURRENT_RELEASE_EVIDENCE` | `tools/validate_repository.py` | repository root and UTC time | All findings cleared |
| Shared source identity | [SHA256SUMS](../shared/data/sample/SHA256SUMS) | `STATIC_CONTRACT` | Maintained fixture generator | source SHA-256 and schema version | Checksum and generator verification pass |
| V1 manifest | [manifest.json](../artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) | `CURRENT_RUNTIME` | V1 wrapper | `v1-cfee4c8526de45b0` | V1 regression passes |
| V1 data and results | [V1 run directory](../artifacts/runs/v1/v1-cfee4c8526de45b0/) | `CURRENT_RUNTIME` | V1 baseline runner | V1 run ID and `SHA256SUMS` | Frozen expected results match |
| V1 structured log | [v1_run.jsonl](../artifacts/runs/v1/v1-cfee4c8526de45b0/logs/v1_run.jsonl) | `CURRENT_RUNTIME` | V1 baseline runner | `v1-cfee4c8526de45b0` | Manifest and checksums agree |
| V2 manifest | [manifest.json](../artifacts/runs/v2/v2-release-20260819-008/manifest.json) | `CURRENT_RUNTIME` | V2 pipeline | `v2-release-20260819-008` | Success and all blocker gates pass |
| V2 structured log | [etl_events.jsonl](../artifacts/runs/v2/v2-release-20260819-008/evidence/etl_events.jsonl) | `CURRENT_RUNTIME` | V2 pipeline logger | `v2-release-20260819-008` | Required stage and completion events present |
| V2 DQ results | [dq_results.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json), [dq_summary.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.json), and [dq_summary.csv](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.csv) | `CURRENT_RUNTIME` | V2 DQ engine | V2 run ID and executed rule set | Publication rules pass |
| V2 row/warehouse reconciliation | [row_reconciliation.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/row_reconciliation.json) and [warehouse_validation.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json) | `CURRENT_RUNTIME` | V2 pipeline and warehouse loader | V2 run ID and source identity | Row balance, fact identity, and FK checks pass |
| V2 curated output | [curated_tickets.csv](../artifacts/runs/v2/v2-release-20260819-008/data/curated_tickets.csv) | `CURRENT_RUNTIME` | V2 transactional publisher | V2 run ID and checksum | Read-back and contract checks pass |
| Immutable V2 run dashboard | [Run dashboard](../artifacts/runs/v2/v2-release-20260819-008/dashboard/index.html) | `CURRENT_RUNTIME` | V2 pipeline dashboard stage | V2 run ID and source hash | Checksummed V2 run passes |
| Comparison package | [Current comparison directory](../artifacts/comparisons/cmp-b0628ba8e08ebee1/) | `CURRENT_RUNTIME` | Independent comparison | comparison, V1, V2, source, mapping, and policy identities | Overall comparison and checksums pass |
| Comparison structured log | [comparison.jsonl](../artifacts/comparisons/cmp-b0628ba8e08ebee1/logs/comparison.jsonl) | `CURRENT_RUNTIME` | Independent comparison engine | `cmp-b0628ba8e08ebee1` | Manifest and checksums agree |
| Comparison-aware release dashboard | [Release dashboard](../artifacts/release/dashboard/index.html) | `CURRENT_RELEASE_EVIDENCE` | `scripts/build_release_dashboard.py` | V2 and comparison identities | Build manifest and dashboard tests pass |
| Screenshot provenance | [screenshot_manifest.json](../artifacts/release/screenshot_manifest.json) | `CURRENT_RELEASE_EVIDENCE` | Browser capture and release evidence generator | V2 run ID, comparison ID, hashes, capture UTC | Every listed screenshot hash agrees |
| HTML dashboard screenshots | [Screenshot directory](../artifacts/release/dashboard/screenshots/) | `CURRENT_RELEASE_EVIDENCE` | Local static dashboard browser capture | Screenshot manifest identity | Presentation evidence only; not Power BI |
| Eight-screen HTML reference gallery | [Page index](../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) and [visual manifest](../V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv) | `STATIC_PRESENTATION_EVIDENCE` | Verified local dashboard browser capture | `v2-release-20260819-008` and `cmp-b0628ba8e08ebee1` | Every page visible and every image hash recorded; not Power BI |
| Release verification | [Summary and logs](../artifacts/release/verification/) | `CURRENT_RELEASE_EVIDENCE` | Release verifier | commands, times, exit codes, test counts, log hashes | Every required check passes |
| Mapping set | [V1-to-V2 mapping directory](v1-v2/) | `HUMAN_REVIEWED_CONTRACT` | Mapping owners | mapping version or commit | Coverage validator passes |
| Mermaid diagram source | [Eleven Mermaid diagrams](diagrams/README.md) | `STATIC_DOCUMENTATION` | Documentation maintainers | documentation version | Source remains reviewable and renderable |
| Rendered diagram gallery | [Diagram gallery](diagrams/gallery.md) and [rendered files](diagrams/rendered/) | `STATIC_DOCUMENTATION` | Diagram rendering workflow | Mermaid source identity | Render inventory and source correspondence agree |
| Power BI design | [Power BI build pack](../V2_modernisation_analytics/bi/) | `STATIC_BUILD_SPECIFICATION` | BI owner | specification version or commit | Never sufficient alone for a PBIX claim |
| Real PBIX | `V2_modernisation_analytics/bi/NOC_Insight_Dashboard.pbix` | `ABSENT` | Power BI Desktop | PBIX hash and report version | Desktop build, refresh, inventory, and reconciliation complete |
| Power BI refresh/KPI export | Future `artifacts/runs/v2/<v2_run_id>/bi/` | `PLANNED` | Real PBIX refresh process | V2 run ID, PBIX hash, source identity | DAX/Python/SQL comparison passes |
| Workflow evidence | GitHub Actions run and uploaded artifact | `CURRENT_MACHINE_EVIDENCE` only after hosted run | `.github/workflows/` | commit, workflow, and hosted run ID | Required hosted checks green |
| Decisions | [decision-log.md](governance/decision-log.md) and [ADR index](governance/adrs/README.md) | `HUMAN_REVIEWED_DECISION` | Decision owner | decision ID, date, and status | Accepted decision only |
| Risks/issues | [risk-and-issues-register.md](governance/risk-and-issues-register.md) | `HUMAN_REVIEWED_REGISTER` | Risk owners | review date and status | Open blockers handled |
| Example events and manifest | [Sample-only directory](../examples/sample_logs_only/) | `SAMPLE_NON_RUNTIME` | Documentation maintainer | embedded `sample=true` label | Never supports a runtime or release claim |

## Evidence classes

- `CURRENT_RUNTIME`: emitted by the exact committed V1, V2, or comparison run identified above.
- `CURRENT_RELEASE_EVIDENCE`: generated to verify or present this bundled release; not production operating history.
- `CURRENT_MACHINE_EVIDENCE`: valid only for the machine, commit, command, and time recorded by its producer.
- `STATIC_CONTRACT`: maintained source or rule material whose identity is verified but which is not execution evidence.
- `STATIC_DOCUMENTATION`: explanatory or rendered design material; never runtime proof.
- `STATIC_PRESENTATION_EVIDENCE`: a traceable visual preview of a verified executable artefact; never proof of a different tool such as Power BI Desktop.
- `STATIC_BUILD_SPECIFICATION`: an implementation recipe that is not the implemented binary report.
- `SAMPLE_NON_RUNTIME`: invented examples that must retain `sample=true` and never support success claims.
- `ABSENT` and `PLANNED`: explicit non-claims, not failed or hidden successes.

## Evidence integrity rules

- Treat each manifest plus its `SHA256SUMS` file as the boundary for an immutable run or comparison package.
- Never edit a generated runtime log, DQ result, manifest, checksum, verification log, or screenshot manifest in place.
- A rerun uses a new V1, V2, comparison, or local-execution identity rather than overwriting committed evidence.
- A current path must be produced by the documented command from the recorded code, contract, configuration, and source identities.
- A screenshot is presentation evidence only. Its manifest must bind it to the dashboard and runtime identities.
- Mermaid sources and renders describe design; they do not prove execution.
- No success index may point to failed, missing, sample, planned, deferred, or blocked material as if it had passed.
- If a release copies selected evidence, its release manifest records source paths, original IDs, hashes, and redaction or minimisation decisions.
