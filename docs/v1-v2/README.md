# V1-to-V2 alignment contract

This directory is the authoritative cross-version explanation. It prevents the repository from presenting two folders without proving how they relate.

## Version identity

- `V1_operational_baseline/` is a frozen, declared, reproducible SQL-style baseline. It answers bounded count and grouped-count questions using a six-field projection. It is not described as proven historical production.
- `V2_modernisation_analytics/` is the maintained batch implementation. It validates the fuller current contract, derives versioned impact/risk fields, publishes evidence, and generates a portable HTML dashboard.
- `shared/` owns the one verified comparison fixture and its schema/checksum.
- `comparison/` owns independent comparison logic. It reads V1 and V2 outputs; it must not import V2 business-rule functions to “verify” V2.
- `V2_modernisation_analytics/bi/` is the single portable build-pack authority. Until a real PBIX is assembled, refreshed, reconciled, and catalogued, its status is `STATIC_BUILD_SPECIFICATION`.

## Required relationship labels

| Label | Meaning |
|---|---|
| `retained` | Same analytical meaning is preserved and parity is required |
| `intended_correction` | Earlier behaviour was wrong or unsafe; a decision and migration note are required |
| `extension` | V2 adds a governed capability absent from V1 |
| `retirement` | A source or behaviour is deliberately not published in V2 |
| `blocked` | Capability is valid in principle but required data/evidence is absent |
| `not_applicable` | Capability does not apply to a version or scope |

## Mapping set

- `component-mapping.csv` maps architecture and operational capabilities.
- `schema-mapping.csv` maps all 23 source fields and 13 derived/lineage fields in the 36-column curated projection.
- `transformation-mapping.csv` defines rule versions, null policy, failure policy, and evidence.
- `kpi-mapping.csv` connects definitions, V1 SQL, V2 logic, DAX, tolerance, and limitations.
- `dashboard-mapping.csv` connects questions, pages, visuals, measures, build status, and proof.

No material V1 output may remain unmapped. No V2 KPI or report visual may exist without a catalogue row and evidence route.

## Three clean reviewer routes

1. Reproduce V1 from its own README and capture `v1_run_id` evidence.
2. Install and run V2 from its own README and capture `v2_run_id` evidence.
3. Follow `comparison-runbook.md` to compare both against the same verified input and capture `comparison_id` evidence.

## Supported analytical boundary

Current supported questions cover ticket population, priority, region, product area, downtime, customers affected, error rate, governed severity, high impact, critical/risk signals, current status/backlog, ticket-level SLA compliance, site/root-cause groupings, and current-run data quality.

The synthetic fixture supports opened/resolved timestamps, current backlog, ticket-level SLA compliance, site grouping, and root-cause grouping. Representative trend/ageing, transition/reopen history, SLA pause/calendar policy, exposure-normalised site performance, production telemetry, forecasting/anomaly detection, and predictive breach risk remain blocked. `day_of_week` is derived from the governed synthetic UTC opening timestamp, but this fixed cohort cannot prove production trend or freshness.

## Change discipline

A pull request that changes schema, transformation, KPI, dashboard, V1 expected output, or parity policy must update every affected mapping row, test, diagram, decision, version note, and evidence contract in the same change.
