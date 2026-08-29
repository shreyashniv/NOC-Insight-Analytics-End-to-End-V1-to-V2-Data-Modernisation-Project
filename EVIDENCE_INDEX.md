# Evidence first—reviewer index

This is the short, human-readable front door to the repository’s proof. It answers four questions quickly: **what ran, which release it belongs to, what passed, and where the underlying record lives**.

For evidence classes, producers, identities and release conditions, use the [detailed evidence contract](docs/evidence-index.md). For a visual case-study route, start with the [executive portfolio tour](docs/portfolio/README.md).

> The committed release uses deterministic synthetic data. Its runtime records prove this bounded local execution only; they do not prove production telemetry, a live service, a PBIX, or Power BI Service deployment.

## Current release anchors

| Boundary | Exact identity | Outcome | Authoritative entry point |
|---|---|---:|---|
| V1 declared/reconstructed baseline | `v1-cfee4c8526de45b0` | `PASS` | [V1 manifest](artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) |
| V2 modernisation run | `v2-release-20260819-008` | `PASS` | [V2 manifest](artifacts/runs/v2/v2-release-20260819-008/manifest.json) |
| Independent V1-to-V2 comparison | `cmp-b0628ba8e08ebee1` | `PASS` | [Comparison manifest](artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) |
| Release verification | current bundled release | `11 / 11 PASS` | [Verification summary](artifacts/release/verification/verification_summary.json) |
| Repository integrity | current repository | `PASS · 0 findings` | [Integrity report](artifacts/validation/repository_integrity.json) |

## Proof dashboard

| Assurance question | Current answer | Inspect |
|---|---:|---|
| Did the required automated suites run? | **70 / 70 tests passed** | [Verification summary](artifacts/release/verification/verification_summary.json) and [individual logs](artifacts/release/verification/) |
| Did V2 satisfy its declared data rules? | **17 / 17 rules passed** | [Complete DQ results](artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json) and [reviewer CSV](artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.csv) |
| Did source, accepted, rejected and published rows reconcile? | **32 = 32 + 0** | [Row reconciliation](artifacts/runs/v2/v2-release-20260819-008/evidence/row_reconciliation.json) |
| Did the warehouse load reconcile? | **PASS** | [Warehouse validation](artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json) |
| Did V2 retain the governed V1 meaning? | **288 pass · 4 not applicable · 0 fail** | [Comparison manifest](artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) and [comparison results](artifacts/comparisons/cmp-b0628ba8e08ebee1/results/) |
| Is the repository internally consistent? | **0 validator findings** | [Repository-integrity report](artifacts/validation/repository_integrity.json) |

## Visual and analytical evidence

| What to review | Direct route | Evidence interpretation |
|---|---|---|
| Executive portfolio composition | [Open the offline full-screen tour](docs/portfolio/executive-portfolio.html) | Maintained HTML composition of existing traceable assets; presentation route, not runtime proof |
| Eight dashboard screens | [Complete screenshot gallery](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) | Verified HTML-dashboard captures and Power BI page-design references |
| Comparison-aware analytical experience | [Release dashboard](artifacts/release/dashboard/index.html) | Executable local static HTML; not a live or Power BI report |
| Screenshot identity and hashes | [Visual manifest](V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv) · [release manifest](artifacts/release/screenshot_manifest.json) | Binds captures to V2/comparison identities and SHA-256 values |
| Executive analytical workbook | [Evidence workbook](artifacts/release/NOC_Insight_Analytical_Evidence_Workbook.xlsx) | Seven-sheet review artefact for KPI, DQ, parity, profile, dictionary and evidence navigation |
| Architecture and control views | [Eleven-diagram gallery](docs/diagrams/gallery.md) | Rendered static documentation; not runtime evidence |
| Mermaid source-to-render identity | [Render manifest](docs/diagrams/render_manifest.csv) | Renderer version, source identity and image hashes |
| Business question coverage | [Question-to-evidence map](docs/portfolio/business-question-map.md) | Connects dashboard pages to governed measures, decisions and limitations |

No genuine PBIX or Power BI Desktop screenshot is present. The [Power BI status](V2_modernisation_analytics/bi/STATUS.md) remains `STATIC_BUILD_SPECIFICATION` / `NOT_STARTED` for the PBIX, refresh and Desktop evidence gates.

## Runtime and data-quality records

| Evidence boundary | Direct evidence | What it proves within the current release |
|---|---|---|
| V1 execution | [Structured V1 log](artifacts/runs/v1/v1-cfee4c8526de45b0/logs/v1_run.jsonl) · [results](artifacts/runs/v1/v1-cfee4c8526de45b0/results/) | Baseline start/completion and frozen output identity |
| V2 execution | [ETL event log](artifacts/runs/v2/v2-release-20260819-008/evidence/etl_events.jsonl) | Extract, transform, DQ, publication, warehouse, dashboard and completion stages |
| Source identity | [Source manifest](artifacts/runs/v2/v2-release-20260819-008/evidence/source_manifest.json) | Contract, row count, source hash and synthetic-data label |
| DQ outcomes | [Rule results](artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json) · [summary](artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.json) | Rule-by-rule status, severity, failure count and safe samples |
| Curated publication | [Curated dataset](artifacts/runs/v2/v2-release-20260819-008/data/curated_tickets.csv) | Checksummed output after successful fail-closed gates |
| Warehouse | [SQLite warehouse](artifacts/runs/v2/v2-release-20260819-008/warehouse/noc_insight_warehouse.sqlite) · [validation](artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json) | Loaded analytical model, count/identity reconciliation and FK outcome |
| Comparison | [Structured comparison log](artifacts/comparisons/cmp-b0628ba8e08ebee1/logs/comparison.jsonl) · [summary](artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_summary.md) | Independent comparison start/completion and reviewer-readable result |
| Checksum boundaries | [V1 sums](artifacts/runs/v1/v1-cfee4c8526de45b0/SHA256SUMS) · [V2 sums](artifacts/runs/v2/v2-release-20260819-008/SHA256SUMS) · [comparison sums](artifacts/comparisons/cmp-b0628ba8e08ebee1/SHA256SUMS) | Exact immutable package inventories |

The [log and evidence guide](logs/README.md) provides plain-language descriptions of these files. Its [machine-readable index](logs/LOG_INDEX.csv) contains 32 current evidence-navigation entries and distinguishes runtime proof from presentation material and samples.

## Method, mapping and governance

| Review area | Open |
|---|---|
| V1-to-V2 ownership and method | [Alignment contract](docs/v1-v2/README.md) |
| Retained, corrected, extended, retired and blocked treatment | [Parity policy](docs/v1-v2/parity-policy.md) and [migration decisions](docs/v1-v2/migration-decisions.md) |
| Field and component coverage | [Component](docs/v1-v2/component-mapping.csv) · [schema](docs/v1-v2/schema-mapping.csv) · [transformation](docs/v1-v2/transformation-mapping.csv) mappings |
| KPI and dashboard lineage | [KPI](docs/v1-v2/kpi-mapping.csv) · [dashboard](docs/v1-v2/dashboard-mapping.csv) mappings |
| Decisions and architecture records | [Decision log](docs/governance/decision-log.md) · [ADR index](docs/governance/adrs/README.md) |
| Delivery risks and open limitations | [Risk register](docs/governance/risk-and-issues-register.md) · [known gaps](docs/v1-v2/known-gaps.md) |
| Operational run and recovery | [Operations runbook](docs/runbooks/operations.md) |
| Provenance and claim vocabulary | [Data provenance](DATA_PROVENANCE.md) · [authenticity policy](AUTHENTICITY.md) |

## Evidence interpretation rules

- Treat a manifest and its `SHA256SUMS` as the immutable boundary for a run or comparison.
- A dashboard screenshot is presentation evidence; it cannot prove Power BI Desktop execution or production freshness.
- A Mermaid diagram explains architecture or intent; it cannot prove that a runtime stage executed.
- Files under `examples/sample_logs_only/` are `SAMPLE_NON_RUNTIME` and never support a success claim.
- Conditional or unavailable checks remain `NOT_APPLICABLE`, `DEFERRED`, `BLOCKED_MISSING_DATA`, `PLANNED` or `ABSENT`; they are not counted as passes.
- A new execution receives a new V1, V2, comparison or local-execution identity. Current generated evidence is not edited in place.

## Recommended review sequence

1. Confirm the three release identities in this page and their manifests.
2. Read the release verification summary before opening individual logs.
3. Review DQ, row reconciliation and warehouse validation together.
4. Review the independent comparison and the five V1-to-V2 mapping tables.
5. Use screenshot and diagram manifests to interpret visual evidence correctly.
6. Finish with limitations, risks, provenance and the Power BI status before making a completion judgement.

This ordering keeps the review evidence-led: **identity first, results second, presentation third, boundaries always visible**.
