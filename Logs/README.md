# Logs and evidence navigation

This directory is a human-readable index. It does not duplicate, edit, or replace the authoritative evidence stored under `artifacts/`. Use the links below to review the current release without searching through generated folders.

## Two-minute reviewer route

1. Open the [release verification summary](../artifacts/release/verification/verification_summary.json) and confirm every required command has `status=PASS`.
2. Confirm the V1, V2, and comparison identities in the table below.
3. Read the three structured JSONL logs in order: V1, V2, then comparison.
4. Use the V2 DQ and reconciliation files to explain why publication was allowed.
5. Use screenshots and diagrams only for presentation and design context; they do not replace runtime evidence.

## Current release identity

| Boundary | Current identity | Primary manifest |
|---|---|---|
| V1 declared/reconstructed baseline | `v1-cfee4c8526de45b0` | [V1 manifest](../artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) |
| V2 modernisation run | `v2-release-20260819-008` | [V2 manifest](../artifacts/runs/v2/v2-release-20260819-008/manifest.json) |
| Independent V1-to-V2 comparison | `cmp-b0628ba8e08ebee1` | [Comparison manifest](../artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) |

These three IDs are the join keys for the current evidence story. A log without
its matching manifest and `SHA256SUMS` boundary is an event record, not a
self-sufficient proof package.

## Observability story

The repository implements bounded, file-based observability for a deterministic
synthetic release. It records what each layer started, completed, validated, and
published. It does not claim a production monitoring platform.

| Layer | Primary signal | What it proves | What it does not prove |
|---|---|---|---|
| V1 baseline | 2 structured events + manifest | The declared/reconstructed baseline started and completed for the recorded source identity | Historical production operation or service uptime |
| V2 pipeline | 9 structured stage events + DQ/warehouse evidence | Extract, transform, validation, publication, warehouse, and dashboard stages completed for the current run | Streaming ingestion, scheduler health, or live freshness |
| Independent comparison | 2 structured events + PAR results | The named V1 and V2 packages entered and passed the independent comparison boundary | That every future dataset or policy change will pass |
| Release verification | 11 command logs + indexed summary | Required validation, tests, compilation, fixture, and checksum commands passed for this bundled release | Hosted CI history or a security certification |
| Presentation evidence | Screenshot and diagram manifests | Visual files are traceable to their stated sources and hashes | Power BI provenance, real-time behavior, or production telemetry |

## Evidence labels

- `CURRENT_RUNTIME` means the file was emitted by the identified V1, V2, or comparison execution and is authoritative only with its manifest and checksums.
- `CURRENT_RELEASE_EVIDENCE` means the file was produced while verifying or presenting the identified release. It supports the release but is not a production-operating-history claim.
- `STATIC_DOCUMENTATION` means maintained explanatory or design material. It is not proof that a runtime action occurred.
- `SAMPLE_NON_RUNTIME` means an intentionally invented format example. It must never be used as execution evidence.
- `ABSENT` or `PLANNED` means the repository deliberately makes no implementation claim for that item.

The machine-readable companion to this page is [LOG_INDEX.csv](LOG_INDEX.csv).
Its `index_id` is unique, `current_identity` names the boundary, `path` is
repository-relative, and `authoritative_for` states the narrow claim that the
item can support. The first row points reviewers to the release verification
summary; grouped prefixes then expose runtime, DQ, verification, visual,
diagram, Power BI, and sample-only evidence.

## Current structured runtime logs

| Class | Scope | Exact current log | Records | What it shows |
|---|---|---|---:|---|
| `CURRENT_RUNTIME` | V1 baseline | [v1_run.jsonl](../artifacts/runs/v1/v1-cfee4c8526de45b0/logs/v1_run.jsonl) | 2 | Baseline start and successful completion, including run/source identity |
| `CURRENT_RUNTIME` | V2 pipeline | [etl_events.jsonl](../artifacts/runs/v2/v2-release-20260819-008/evidence/etl_events.jsonl) | 9 | Extract, transform, row-quality, DQ, publication, warehouse, dashboard, and completion events |
| `CURRENT_RUNTIME` | Independent comparison | [comparison.jsonl](../artifacts/comparisons/cmp-b0628ba8e08ebee1/logs/comparison.jsonl) | 2 | Comparison start and completion with V1/V2 identities and gate outcome |

These 13 JSONL records are the committed runtime event history for this bounded synthetic release. They are not production telemetry. A future run must use a new immutable run or comparison ID rather than rewriting these files.

The count is intentionally small. These are lifecycle/audit events, not
high-volume operational telemetry, distributed traces, or long-term monitoring
history.

## Data-quality and reconciliation evidence

All paths below belong to `v2-release-20260819-008` and are `CURRENT_RUNTIME`.

| Evidence | Exact path | Reading purpose |
|---|---|---|
| Complete rule results | [dq_results.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json) | Rule-by-rule status, severity, failures, and safe samples |
| Machine-readable summary | [dq_summary.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.json) | Overall DQ status and counts |
| Reviewer-friendly summary | [dq_summary.csv](../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.csv) | Tabular rule outcome review |
| Row reconciliation | [row_reconciliation.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/row_reconciliation.json) | Source, accepted, rejected, and published row balance |
| Warehouse validation | [warehouse_validation.json](../artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json) | Fact, identity, and foreign-key validation |

## Release verification logs

The [verification summary](../artifacts/release/verification/verification_summary.json) is the authoritative index for these `CURRENT_RELEASE_EVIDENCE` files. It records commands, timestamps, exit codes, observed test counts, and log hashes.

| Check | Exact log |
|---|---|
| Repository validator | [01_repository_validator.log](../artifacts/release/verification/01_repository_validator.log) |
| Shared source contract tests | [02_shared_source_contract.log](../artifacts/release/verification/02_shared_source_contract.log) |
| V1 baseline tests | [03_v1_baseline.log](../artifacts/release/verification/03_v1_baseline.log) |
| V2 modernisation tests | [04_v2_modernisation.log](../artifacts/release/verification/04_v2_modernisation.log) |
| Independent comparison tests | [05_v1_v2_comparison.log](../artifacts/release/verification/05_v1_v2_comparison.log) |
| Python compilation | [06_python_compileall.log](../artifacts/release/verification/06_python_compileall.log) |
| Canonical fixture verification | [07_canonical_fixture.log](../artifacts/release/verification/07_canonical_fixture.log) |
| Immutable V1 verification | [08_immutable_v1_verify_only.log](../artifacts/release/verification/08_immutable_v1_verify_only.log) |
| V1 checksum verification | [09_v1_sha256sums.log](../artifacts/release/verification/09_v1_sha256sums.log) |
| V2 checksum verification | [10_v2_sha256sums.log](../artifacts/release/verification/10_v2_sha256sums.log) |
| Comparison checksum verification | [11_comparison_sha256sums.log](../artifacts/release/verification/11_comparison_sha256sums.log) |

## Dashboard, screenshot, and diagram evidence

| Class | Evidence | Exact location | Important interpretation |
|---|---|---|---|
| `CURRENT_RELEASE_EVIDENCE` | Comparison-aware dashboard | [Open the static HTML dashboard](../artifacts/release/dashboard/index.html) | Eight-screen local HTML report; not Power BI and not a live service |
| `CURRENT_RELEASE_EVIDENCE` | Screenshot provenance | [screenshot_manifest.json](../artifacts/release/screenshot_manifest.json) | Binds every committed screenshot to the V2 run, comparison, hashes, capture time, and browser tool |
| `CURRENT_RELEASE_EVIDENCE` | HTML dashboard screenshots | [Screenshot directory](../artifacts/release/dashboard/screenshots/) | Captures of the local static HTML dashboard; not Power BI screenshots |
| `STATIC_PRESENTATION_EVIDENCE` | Complete eight-screen HTML gallery | [Page index](../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) | Every dashboard screen is visible and labelled as an HTML/Power BI design preview; not Power BI evidence |
| `STATIC_PRESENTATION_EVIDENCE` | HTML gallery manifest | [visual_manifest.csv](../V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv) | Binds all eight preview files to exact run/comparison IDs, capture times, dimensions and hashes |
| `STATIC_DOCUMENTATION` | Mermaid sources | [Eleven Mermaid diagrams](../docs/diagrams/README.md) | Source-controlled design and flow documentation |
| `STATIC_DOCUMENTATION` | Rendered diagram gallery | [Diagram gallery](../docs/diagrams/gallery.md) | Human-readable navigation to the rendered Mermaid images |
| `STATIC_DOCUMENTATION` | Rendered diagram files | [Rendered directory](../docs/diagrams/rendered/) | Portable visual renderings; they remain documentation rather than runtime proof |
| `STATIC_DOCUMENTATION` | Diagram render manifest | [render_manifest.csv](../docs/diagrams/render_manifest.csv) | Maps all eleven source sections to PNG/SVG hashes and Mermaid renderer version |

The Power BI material under [V2_modernisation_analytics/bi](../V2_modernisation_analytics/bi/) is a `STATIC_BUILD_SPECIFICATION`. No real PBIX or Power BI screenshot is claimed. Read [the screenshot policy](../V2_modernisation_analytics/bi/screenshots/README.md) before adding any Power BI evidence.

## Sample-only formats

| Class | Example | Exact path | Rule |
|---|---|---|---|
| `SAMPLE_NON_RUNTIME` | Example structured events | [sample_events.jsonl](../examples/sample_logs_only/sample_events.jsonl) | Every record says `sample=true`; never use as proof of execution |
| `SAMPLE_NON_RUNTIME` | Example manifest | [sample_manifest.json](../examples/sample_logs_only/sample_manifest.json) | Demonstrates safe fields only; not a run manifest |
| `SAMPLE_NON_RUNTIME` | Interpretation guide | [Sample log README](../examples/sample_logs_only/README.md) | Defines the separation between examples and machine evidence |

## Review sequence

1. Confirm the three current identities above.
2. Open the corresponding manifests and verify each `SHA256SUMS` file.
3. Read the three structured runtime logs.
4. Review DQ and reconciliation evidence for the V2 run.
5. Read the release verification summary before individual verification logs.
6. Use the screenshot manifest and diagram gallery for presentation evidence.
7. Treat everything under `examples/sample_logs_only/` as non-runtime material.

## Deliberately absent signals

No file in this repository proves production scheduler uptime, API availability,
stream lag, service refresh, external alert delivery, device health, network
telemetry, user activity, or incident-response performance. Those capabilities
remain deferred or `BLOCKED_MISSING_DATA` until governed sources, services,
retention, and operating controls exist.
