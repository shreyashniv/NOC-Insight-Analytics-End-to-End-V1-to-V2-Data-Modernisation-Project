# Business-question and decision map

This page explains what each dashboard screen is for, which governed measures support it, how a reviewer can interpret the current synthetic result, and where the supporting evidence lives.

[Return to the portfolio tour](README.md) · [Open all dashboard captures](../../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [Review the KPI catalogue](../../V2_modernisation_analytics/docs/kpi-catalogue.md)

> These questions are supported for the current deterministic ticket snapshot. Trend, forecasting, anomaly, transition-history, exposure-normalised site performance, production freshness and live monitoring questions remain outside the proven boundary.

## Decision coverage by screen

| Screen | Operational questions | Governed measures and dimensions | Current synthetic reading | Decision use within scope | Evidence route |
|---|---|---|---|---|---|
| 01 · Executive Overview | How large is the workload? How much remains unresolved? What is the SLA and customer-impact picture? Is the release trustworthy? | Total, resolved, backlog, SLA rate and denominator, customers affected, downtime, DQ and parity status | 32 total; 24 terminal; 8 backlog; 66.7% SLA; 50,910 affected customers; 688.5 downtime minutes | Set the agenda for a bounded operations review and identify which lens deserves deeper inspection | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png) · [KPI catalogue](../../V2_modernisation_analytics/docs/kpi-catalogue.md) |
| 02 · Volume & Backlog | How is the current workload divided across lifecycle states? How much is unresolved? | Opened, resolved, backlog, status counts, opened month | 8 of 32 remain Open/In Progress; all fixture openings are in the governed January 2026 cohort | Separate delivered from unresolved work; do not infer trend from the single fixed cohort | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/02_volume_and_backlog.png) · [dashboard mapping](../v1-v2/dashboard-mapping.csv) |
| 03 · Priority & Severity | How does declared business priority compare with modelled incident severity? | P1–P4 counts, average severity, severity bands, critical count/rate | Priority is intentionally balanced at 8 each; severity has 3 High, 10 Medium, 19 Low and 0 in the 80–100 band | Inspect two different urgency lenses without pretending they are the same measure | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/03_priority_and_severity.png) · [metric rationale](../../V2_modernisation_analytics/docs/metric-rationale.md) |
| 04 · Region & Site | Where are tickets recorded? Are all governed locations represented? | Counts by four regions and 16 sites | 8 tickets per region and 2 per site by fixture design | Verify geographical coverage and navigation; do not claim a real hotspot from balanced synthetic data | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/04_region_and_site.png) · [visual inventory](../../V2_modernisation_analytics/bi/visuals.csv) |
| 05 · Product & Root Cause | Which service areas and causes are represented? Is unknown classification visible? | Counts by product area and root cause | 8 per product; Configuration, Hardware and Unknown have 8 each; Carrier and Software have 4 each | Show root-cause coverage and keep uncertainty visible for future data-improvement work | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/05_product_and_root_cause.png) · [source contract](../../shared/data/contracts/tickets_source.schema.json) |
| 06 · SLA & Lifecycle | How many tickets are SLA eligible? What percentage met target? What does the resolution distribution look like? Who owns the work? | Eligible, met, compliance rate, average/P50/P90 resolution, duration bands, owning team | 24 eligible; 16 met; 66.7%; 12.44h mean; 7.92h P50; 26.55h P90; 8 tickets per team | Review target attainment and distribution shape while keeping unresolved tickets out of the denominator | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/06_sla_and_lifecycle.png) · [measure definitions](../../V2_modernisation_analytics/bi/measures.csv) |
| 07 · Risk & Critical | Which tickets meet governed risk, critical or high-impact rules? Are sensitive-event flags visible separately? | Critical, risk, high impact, security incident and data-loss counts/rates | 8 critical; 16 risk; 3 high impact; 3 security flags; 1 data-loss flag | Focus review attention without treating rules as predictive probabilities or security-incident validation | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/07_risk_and_critical.png) · [metric rationale](../../V2_modernisation_analytics/docs/metric-rationale.md) |
| 08 · Data Quality & V1→V2 | Which data rules ran? Did parity hold? Which exact inputs and release identities support the report? | DQ passed/failed/not evaluated, comparison passed/failed/not applicable, source hash, V2 and comparison IDs | 17/17 DQ passed; 288 parity checks passed; 4 not applicable; 0 failed | Determine whether the analytical output is eligible for review and follow the exact evidence package | [Screenshot](../../V2_modernisation_analytics/bi/screenshots/html_reference/08_data_quality_and_v1_v2_comparison.png) · [evidence index](../../EVIDENCE_INDEX.md) |

## Measures that require careful interpretation

The current release deliberately matches each question to a different visual form: bounded composition uses donuts, region/site and product/cause intersections use heat matrices, ticket exposure uses an impact/risk scatter, SLA attainment uses a double ring plus an explicit met-to-eligible ratio strip, and assurance uses a DQ radial with a segmented parity bar. These are analytical views of one deterministic synthetic snapshot—not production telemetry, causal analysis or a time series.

| Measure | Correct reading | Incorrect reading to avoid |
|---|---|---|
| Backlog | Current snapshot records not in Resolved/Closed status | A historical ageing trend or proof of persistent operational debt |
| SLA compliance | Eligible terminal tickets resolved within their ticket target | Service-level compliance under business calendars, pause rules or contractual exclusions that are not modelled |
| Severity score | Versioned 0–100 analytical rule combining governed synthetic attributes | A probability, machine-learning prediction or certified incident classification |
| Critical flag | Rule-based current-ticket indicator | A claim that a real critical incident occurred |
| Risk flag | Rule-based prioritisation signal | Predictive breach probability or independently validated security risk |
| Customers affected | Sum of synthetic ticket-level affected-customer values | Deduplicated real customer exposure |
| Customer-minutes impacted | Customers affected multiplied by ticket downtime as a heuristic | Revenue loss, compensation, unique customer duration or causal impact |
| Site/region distribution | Count by recorded governed category | Exposure-normalised performance, reliability or location benchmarking |
| Opened month | The month present in the fixed source cohort | A representative time series, seasonality result or production trend |

## Decision-to-lineage route

For any number shown in the dashboard, review in this order:

1. **Definition:** [KPI catalogue](../../V2_modernisation_analytics/docs/kpi-catalogue.md).
2. **Cross-version treatment:** [KPI mapping](../v1-v2/kpi-mapping.csv) and [dashboard mapping](../v1-v2/dashboard-mapping.csv).
3. **Source and transform:** [schema mapping](../v1-v2/schema-mapping.csv), [transformation mapping](../v1-v2/transformation-mapping.csv), [metric rationale](../../V2_modernisation_analytics/docs/metric-rationale.md), and [validation rules](../../V2_modernisation_analytics/docs/validation-rules.md).
4. **Runtime identity:** [V2 manifest](../../artifacts/runs/v2/v2-release-20260819-008/manifest.json).
5. **Quality:** [DQ results](../../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_results.json), [row reconciliation](../../artifacts/runs/v2/v2-release-20260819-008/evidence/row_reconciliation.json), and [warehouse validation](../../artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json).
6. **V1 continuity where applicable:** [comparison manifest](../../artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_manifest.json) and its [results](../../artifacts/comparisons/cmp-b0628ba8e08ebee1/results/).
7. **Presentation identity:** [visual manifest](../../V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv).

## Questions the current repository does not answer

The following are sensible NOC questions, but answering them honestly requires more data or external evidence:

- Are ticket volumes increasing over representative weeks, months or years?
- Which site has the worst exposure-normalised reliability?
- How often are tickets reopened or reassigned, and where do transitions stall?
- How do business calendars, pauses and contractual exclusions change SLA performance?
- Can an incident be predicted before breach or automatically classified from telemetry?
- Is the dashboard fresh against a live source, gateway or streaming platform?
- Has a PBIX refreshed cleanly and reconciled its DAX results with the governed output?
- Did an external page, ticket or alert reach the intended human owner?

These remain `BLOCKED_MISSING_DATA`, `DEFERRED`, `PLANNED` or `ABSENT` in the [known-gaps register](../v1-v2/known-gaps.md) and [Power BI status](../../V2_modernisation_analytics/bi/STATUS.md). Their explicit absence is a control, not a hidden pass.
