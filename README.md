<div align="center">

# NOC Insight Analytics

<p><strong>A governed V1 → V2 analytics-modernisation case study for network operations</strong></p>

**Preserve analytical meaning. Add operational depth. Prove every release.**

`DECLARED V1 BASELINE` · `EXECUTABLE V2 PIPELINE` · `INDEPENDENT PARITY` · `EVIDENCE-FIRST DELIVERY`

[Executive portfolio tour](docs/portfolio/README.md) · [Open full-screen portfolio](docs/portfolio/executive-portfolio.html) · [Eight-screen gallery](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [Follow the evidence](EVIDENCE_INDEX.md)

</div>

---

This repository shows how a small SQL-style NOC reporting baseline can be modernised into a governed analytical product without losing the meaning of the original measures. It combines a versioned source contract, deterministic data, fail-closed quality rules, typed transformations, an analytical warehouse, eight decision-oriented dashboard screens, independent V1-to-V2 reconciliation, release verification, logs, diagrams, governance, and a portable Power BI build pack.

The project is deliberately reviewable end to end. A recruiter can understand the story, an analyst can inspect the decisions and measures, an engineer can reproduce the pipeline, and an assurance reviewer can trace every success claim to a run identity, manifest, log, test, or checksum.

> **Truth boundary:** the bundled 32-ticket dataset is deterministic synthetic training data. The dashboard shown here is a verified local HTML analytical experience and a Power BI page-design reference—not a PBIX export, live feed, production deployment, or Power BI Service report.

## The release in one view

[![Executive Overview from the verified local dashboard](V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png)](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md)

<div align="center">

*Executive Overview · click the image to enter the complete eight-screen visual gallery*

</div>

| Current proof point | Verified result | Why it matters |
|---|---:|---|
| Release tests | **70 / 70 passed** | Contract, V1, V2 and comparison suites executed successfully |
| Release gates | **11 / 11 passed** | Validation, compilation, fixture, immutable-run and checksum gates passed |
| V2 data-quality rules | **17 / 17 passed** | No blocker or high-severity rule was bypassed |
| V1-to-V2 comparison | **288 passed · 4 not applicable · 0 failed** | Retained analytical meaning is independently reconciled |
| Repository-integrity findings | **0** | The full repository validator reported no findings |
| Reviewable visual evidence | **8 dashboard screens · 11 diagram renders** | The analytical and engineering story is visible before code review |
| Reviewer log catalogue | **32 indexed evidence entries** | Runtime, DQ, verification and presentation evidence has a direct route |

These results apply only to the current committed synthetic reference release identified in [the evidence ledger](#current-evidence-ledger).

## Start here—choose your review route

| If you are a… | Start with | Then inspect | Typical outcome |
|---|---|---|---|
| Recruiter or hiring manager | [Executive portfolio tour](docs/portfolio/README.md) | [Dashboard gallery](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) | Understand the problem, scope, visual output and professional delivery story |
| NOC or operations stakeholder | [Business-question map](docs/portfolio/business-question-map.md) | [Executive dashboard](artifacts/release/dashboard/index.html) | See which operational questions the current bounded model answers |
| Data analyst or BI developer | [KPI catalogue](V2_modernisation_analytics/docs/kpi-catalogue.md) | [Power BI build pack](V2_modernisation_analytics/bi/README.md) | Review definitions, visual intent, DAX, Power Query and reconciliation routes |
| Analytics or data engineer | [Current architecture](V2_modernisation_analytics/docs/architecture.md) | [V2 implementation](V2_modernisation_analytics/README.md) | Reproduce the governed pipeline, warehouse and publication controls |
| Assurance or code reviewer | [Evidence index](EVIDENCE_INDEX.md) | [Logs](logs/README.md) and [V1-to-V2 contract](docs/v1-v2/README.md) | Trace claims to manifests, rules, checksums, comparisons and known boundaries |
| Maintainer or operator | [Operations runbook](docs/runbooks/operations.md) | [Governance](docs/governance/) and [contribution rules](CONTRIBUTING.md) | Run, recover, change and release the project without weakening its controls |

For a time-boxed walkthrough, use the [5-, 15- and 30-minute reviewer routes](docs/portfolio/reviewer-routes.md).

## The decision problem

A NOC dashboard is valuable only when its numbers are governed and its operational meaning survives change. This case study therefore treats modernisation as three connected responsibilities:

1. **Decision support:** make demand, backlog, priority, service impact, SLA, ownership, risk and data quality visible.
2. **Analytical continuity:** preserve the six V1 fields and independently prove retained row and KPI meaning in V2.
3. **Delivery trust:** publish only after contracts, quality, warehouse reconciliation, tests, logs, manifests and checksums agree.

The result is not just a collection of dashboard pages. It is a bounded analytical product with a traceable path from source row to business question to evidence.

## What the current synthetic cohort says

The figures below are exact results for the committed deterministic fixture. They demonstrate the analytical design; they do **not** describe a real organisation or production network.

| Operational lens | Current bounded answer | Interpretation |
|---|---|---|
| Demand and backlog | **32 tickets; 24 terminal; 8 backlog** | One quarter of the cohort remains Open or In Progress |
| SLA performance | **16 of 24 eligible tickets met target—66.7%** | Unresolved tickets are excluded from the SLA denominator by policy |
| Resolution shape | **12.44h average; 7.92h P50; 26.55h P90** | The upper tail is materially longer than the median and deserves separate review |
| Service impact | **50,910 customers affected; 688.5 downtime minutes** | Impact and duration can be reviewed together rather than as isolated counts |
| Risk signals | **8 critical; 16 risk; 3 high impact** | Governed flags expose different decision lenses; they are not interchangeable labels |
| Root-cause coverage | **Configuration 8; Hardware 8; Unknown 8; Carrier 4; Software 4** | “Unknown” remains visible rather than being silently forced into a known category |
| Geographic/product distribution | **8 per region and 8 per product area** | The fixture is intentionally balanced and must not be used to claim a real hotspot |
| Data and parity | **17 DQ passes; 288 parity passes; 0 failures** | The published release cleared its bounded quality and alignment gates |

`customer_minutes_impacted` is also calculated as a documented exposure heuristic—customers affected multiplied by ticket downtime. It is not a financial-loss estimate or a measurement of unique customer experience.

## An eight-screen analytical story

The dashboard is arranged as a decision sequence: establish the operating picture, move through volume and impact, find concentrations, assess service performance and risk, and finish with the evidence that makes the release trustworthy. Its visual grammar now uses composition-appropriate graphics—ratio donuts, categorical heat matrices, an impact-versus-risk scatter, an SLA double ring with an explicit ratio strip, and a DQ radial beside a segmented parity bar—rather than relying on repeated card-and-bar layouts.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png"><img src="V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png" alt="Executive Overview dashboard screen" width="100%"></a>
      <br><strong>01 · Executive Overview</strong><br>
      Portfolio ratios, governed outcome donuts, impact context and the release evidence ribbon.
    </td>
    <td width="50%" valign="top">
      <a href="V2_modernisation_analytics/bi/screenshots/html_reference/03_priority_and_severity.png"><img src="V2_modernisation_analytics/bi/screenshots/html_reference/03_priority_and_severity.png" alt="Priority and Severity dashboard screen" width="100%"></a>
      <br><strong>03 · Priority &amp; Severity</strong><br>
      Priority composition beside a separately governed 0–100 severity distribution.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="V2_modernisation_analytics/bi/screenshots/html_reference/06_sla_and_lifecycle.png"><img src="V2_modernisation_analytics/bi/screenshots/html_reference/06_sla_and_lifecycle.png" alt="SLA and Lifecycle dashboard screen" width="100%"></a>
      <br><strong>06 · SLA &amp; Lifecycle</strong><br>
      SLA double ring, met-to-eligible ratio strip, resolution distribution and ownership context.
    </td>
    <td width="50%" valign="top">
      <a href="V2_modernisation_analytics/bi/screenshots/html_reference/08_data_quality_and_v1_v2_comparison.png"><img src="V2_modernisation_analytics/bi/screenshots/html_reference/08_data_quality_and_v1_v2_comparison.png" alt="Data Quality and V1-to-V2 Comparison dashboard screen" width="100%"></a>
      <br><strong>08 · Data Quality &amp; V1→V2 Comparison</strong><br>
      DQ radial, segmented parity bar, run identity and source traceability.
    </td>
  </tr>
</table>

[Browse all eight screens](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [Open the comparison-aware HTML dashboard](artifacts/release/dashboard/index.html) · [Read the question-to-evidence map](docs/portfolio/business-question-map.md)

The screenshots are traceable presentation evidence. Their [visual manifest](V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv) records capture identity, dimensions, hashes, V2 run ID and comparison ID.

## The V1 → V2 modernisation story

![Current implemented V1, V2 and independent-comparison architecture](docs/diagrams/rendered/01_current_implemented_repository.png)

| Boundary | V1—declared/reconstructed baseline | V2—governed modernisation | Independent assurance |
|---|---|---|---|
| Purpose | Freeze the retained analytical meaning | Add governed operational depth and production-style controls | Prove that V2 did not silently change V1 meaning |
| Data | Six retained fields at one row per ticket | 23 contracted source fields → 36 curated fields | Same immutable source identity and checksummed exports |
| Processing | SQLite baseline and five reproducible reports | Extract, type, transform, validate, quarantine, publish, load warehouse and build dashboard | Separate comparison package; no import of V2 business-rule functions |
| Analytics | Counts and grouped counts | Lifecycle, SLA, severity, site, cause, ownership, channel, tier and risk extensions | Ten declared `PAR-001`–`PAR-010` rule families |
| Failure behaviour | Frozen expected-result regression | Fail-closed DQ and atomic publication | Non-zero failure and explicit not-applicable treatment |
| Evidence | Run manifest, structured log, results and checksums | Run manifest, DQ, reconciliation, warehouse validation, logs and checksums | Comparison manifest, row/KPI/mapping evidence and approved-difference policy |

V1 is intentionally described as a **declared/reconstructed baseline**. The repository does not claim that Git history proves it was an earlier production system. V2 preserves the retained fields for parity, classifies new capabilities as extensions, and records the normalised severity model as an intended correction rather than disguising it as old behaviour.

Five mapping tables make this relationship inspectable: [components](docs/v1-v2/component-mapping.csv), [schema](docs/v1-v2/schema-mapping.csv), [transformations](docs/v1-v2/transformation-mapping.csv), [KPIs](docs/v1-v2/kpi-mapping.csv), and [dashboard visuals](docs/v1-v2/dashboard-mapping.csv).

## From source contract to decision evidence

```text
versioned source + SHA-256
          │
          ├── V1 projection ── baseline queries ── frozen results ──┐
          │                                                         │
          └── V2 extract ── typed transform ── fail-closed DQ       │
                                      │                              │
                                      └── atomic publish             │
                                              │                      │
                                              ├── SQLite warehouse   │
                                              ├── KPI evidence       │
                                              └── HTML dashboard     │
                                                                     │
                independent comparison ◄─────────────────────────────┘
                              │
                              └── release tests + logs + checksums
```

The full [Mermaid gallery](docs/diagrams/gallery.md) provides 11 rendered views covering the current repository, target production boundary, comparison sequence, ERDs, fail-closed DQ, CI gates, dashboard navigation, run lifecycle, Power BI evidence path, and contract-change control.

## What is genuinely implemented

| Capability | Delivery status | Direct evidence |
|---|---|---|
| Canonical source contract and deterministic fixture | `VERIFIED` | [Schema and fixture](shared/data/sample/) · [source tests](shared/tests/) · [checksum](shared/data/sample/SHA256SUMS) |
| V1 analytical baseline | `VERIFIED` | [V1 README](V1_operational_baseline/README.md) · [current manifest](artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) |
| V2 ETL and fail-closed data quality | `VERIFIED` | [V2 README](V2_modernisation_analytics/README.md) · [17 rule results](artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json) |
| V2 analytical warehouse | `VERIFIED` | [Warehouse design](V2_modernisation_analytics/docs/warehouse-model.md) · [validation evidence](artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json) |
| Independent V1-to-V2 alignment | `VERIFIED` | [Comparison manifest](artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) · [parity policy](docs/v1-v2/parity-policy.md) |
| Eight-screen local analytical dashboard | `VERIFIED` | [Dashboard gallery](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [release dashboard](artifacts/release/dashboard/index.html) |
| Power BI implementation pack | `STATIC_BUILD_SPECIFICATION` | [Status](V2_modernisation_analytics/bi/STATUS.md) · [Power Query, DAX, model, theme and page specifications](V2_modernisation_analytics/bi/README.md) |
| CI, security, governance and release controls | `IMPLEMENTED` | [Workflows](.github/workflows/) · [release verification](artifacts/release/verification/verification_summary.json) · [governance](docs/governance/) |
| Production source, scheduler, PBIX, Power BI Service and external paging | `DEFERRED` / `ABSENT` | [Known limitations](V2_modernisation_analytics/docs/limitations.md) · [known gaps](docs/v1-v2/known-gaps.md) |

The authoritative meanings of `CURRENT_MACHINE_EVIDENCE`, `STATIC_BUILD_SPECIFICATION`, `SAMPLE_NON_RUNTIME`, `PLANNED` and related labels are defined in [AUTHENTICITY.md](AUTHENTICITY.md).

## Current evidence ledger

| Evidence boundary | Current identity | Outcome | Entry point |
|---|---|---|---|
| V1 baseline | `v1-cfee4c8526de45b0` | `PASS` | [Manifest](artifacts/runs/v1/v1-cfee4c8526de45b0/manifest.json) |
| V2 modernisation | `v2-release-20260819-008` | `PASS` | [Manifest](artifacts/runs/v2/v2-release-20260819-008/manifest.json) |
| Independent comparison | `cmp-b0628ba8e08ebee1` | `PASS` | [Manifest](artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) |
| Release verification | current bundled release | `11 / 11 PASS` | [Verification summary](artifacts/release/verification/verification_summary.json) |
| Repository integrity | current repository | `PASS · 0 findings` | [Integrity report](artifacts/validation/repository_integrity.json) |

Use the [root evidence index](EVIDENCE_INDEX.md) for a concise route, the [detailed evidence contract](docs/evidence-index.md) for evidence classes and release conditions, and the [log guide](logs/README.md) for direct access to runtime and verification records.

## Reproduce the release

Python 3.11 or later is the only runtime requirement for the core reference implementation; the executable core uses the standard library.

From the repository root:

```powershell
python scripts/run_all.py
```

The command verifies the fixture and V1 identities, produces a new immutable V1 run, produces a new V2 run, executes fail-closed DQ and warehouse reconciliation, creates an independent comparison, and builds a comparison-aware dashboard under a unique local-execution directory. It returns a non-zero exit code when a required gate fails.

Use the printed `execution_id` to open:

```text
artifacts/local-executions/<execution_id>/dashboard/index.html
```

Run individual layers while diagnosing:

```powershell
python scripts/run_v1.py --verify-only
python scripts/run_v2.py --run-id v2-local-check
python scripts/compare_v1_v2.py --v1-run-dir artifacts/runs/v1/<v1_run_id> --v2-run-dir artifacts/runs/v2/<v2_run_id>
python tools/validate_repository.py
```

To serve an already-generated dashboard locally after installing the maintained V2 package:

```powershell
python -m pip install -e ./V2_modernisation_analytics
python -m noc_insight serve --dashboard-dir artifacts/local-executions/<execution_id>/dashboard
```

The local server is a review convenience. It is not a streaming source, scheduled service, or production monitoring connection.

## Repository map

```text
.
├── V1_operational_baseline/       declared six-field baseline and regression harness
├── V2_modernisation_analytics/    ETL, DQ, warehouse, dashboard, BI build pack and tests
├── shared/                        canonical source contract, fixture and generator
├── comparison/                    independent reconciliation engine and policies
├── docs/
│   ├── portfolio/                 executive case study and reviewer routes
│   ├── diagrams/                  11 Mermaid sources plus PNG/SVG render evidence
│   ├── v1-v2/                     five mapping sets, parity method and migration decisions
│   ├── governance/                ADRs, decisions, risks, releases and change control
│   └── runbooks/                  operation and recovery guidance
├── logs/                          human and machine-readable evidence navigation
├── scripts/                       V1, V2, comparison and end-to-end entry points
├── tools/                         repository, release and evidence validators
├── examples/sample_logs_only/     explicitly non-runtime format examples
├── artifacts/                     immutable run, comparison and release evidence
└── .github/                       CI, security, dependency and review controls
```

There is one authoritative V1 and one authoritative V2. Duplicate active ETL, warehouse, dashboard or Power BI implementations are not maintained at repository root.

## Analytical and engineering depth

### Contracted data and derived meaning

The source fixture contains 32 tickets and 23 contracted fields spanning lifecycle timestamps, region, 16 sites, product area, priority, status, category, root cause, ownership, channel, customer tier, impact, response, resolution, SLA target, sentiment and controlled security/data-loss flags.

V2 publishes 36 curated fields and records transformation version, run identity and source-row lineage. It derives date and time attributes, resolution hours, a versioned normalised severity score, critical/risk/high-impact flags, and SLA compliance for eligible terminal tickets. The [schema](docs/v1-v2/schema-mapping.csv) and [transformation mappings](docs/v1-v2/transformation-mapping.csv) show the treatment field by field.

### Fail-closed quality and publication

A blocker or high-severity DQ failure prevents curated and warehouse publication. Invalid rows go only to quarantine with safe identifiers and reasons. Successful runs prove:

```text
source rows = accepted rows + rejected rows
```

The warehouse then reconciles fact counts, ticket identity, run identity and foreign keys. Publication is atomic and an existing successful run is never silently overwritten.

### Independent alignment

The comparison engine reads exported V1 and V2 evidence and deliberately does not import V2 transformation functions. Retained fields, schema, rows, grouped results, KPIs, mapping coverage and declared differences are evaluated under ten versioned parity-rule families. Conditional or unavailable controls remain `NOT_APPLICABLE`, `DEFERRED` or `BLOCKED_MISSING_DATA`; they do not inflate pass counts.

### Reviewable operations and governance

The repository includes immutable run directories, structured JSONL events, release logs, SHA-256 inventories, a decision log, ADR index, risk and issue register, release register, data-contract change log, contribution guidance, security policy, authorship, provenance and licensing boundaries.

## Dashboard and Power BI boundary

The executable dashboard contains eight local, self-contained HTML screens:

1. Executive Overview
2. Volume & Backlog
3. Priority & Severity
4. Region & Site
5. Product & Root Cause
6. SLA & Lifecycle
7. Risk & Critical
8. Data Quality & V1-to-V2 Comparison

It is keyboard-navigable, screen-reader labelled, responsive, source/run/comparison aware, and does not require a network dependency. The current images are captures of that executable HTML experience.

The [Power BI build pack](V2_modernisation_analytics/bi/README.md) supplies parameterised Power Query, governed DAX, semantic-model and relationship specifications, page and visual catalogues, a theme, accessibility guidance, SQL reconciliation references and refresh acceptance criteria. It is meaningful implementation material, but it is **not** a PBIX. A PBIX becomes verified only after it is assembled, refreshed on a clean machine, reconciled against Python/SQLite outputs, tested, hashed and catalogued with genuine Power BI Desktop evidence.

## Known boundaries and responsible interpretation

This release proves a portable analytical reference on deterministic synthetic data. It does not prove production scale, real customer impact, historical telemetry, event streaming, repeated snapshots, transition/reopen history, SLA pause calendars, forecasting, anomaly detection, external alert delivery, scheduled Power BI refresh, row-level security, or a deployed service.

Before production use, an accountable owner must approve source rights and classification, configure least-privilege storage and secrets, define retention, test realistic volume and performance, establish incremental/deletion rules, build and validate the PBIX, configure the Power BI Service and gateways, define alert ownership, and record operating evidence. See [limitations](V2_modernisation_analytics/docs/limitations.md), [known gaps](docs/v1-v2/known-gaps.md), [security](SECURITY.md), and [data provenance](DATA_PROVENANCE.md).

## Licence and attribution

Newly written code and documentation are covered by [LICENSE](LICENSE). Synthetic-data scope and reuse boundaries are recorded in [DATA_PROVENANCE.md](DATA_PROVENANCE.md) and [NOTICE](NOTICE). Authorship and adaptation roles are documented in [AUTHORS.md](AUTHORS.md) without erasing unresolved provenance questions for material that was not redistributed.

---

<div align="center">

**A professional analytics repository should make its decisions visible, its numbers reproducible, and its limitations impossible to miss.**

[Portfolio tour](docs/portfolio/README.md) · [Dashboard gallery](V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [Diagram gallery](docs/diagrams/gallery.md) · [Evidence index](EVIDENCE_INDEX.md) · [Logs](logs/README.md)

</div>
