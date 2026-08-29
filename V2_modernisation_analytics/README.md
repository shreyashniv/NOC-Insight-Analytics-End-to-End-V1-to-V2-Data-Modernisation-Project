# V2 modernisation analytics

V2 is the executable modern analytics boundary. It consumes the shared deterministic synthetic ticket fixture, applies typed and versioned transformations, stops on material data-quality failures, publishes a curated CSV atomically, builds a constrained analytical warehouse, and generates an eight-screen local dashboard plus machine-readable evidence.

## Quick start

From repository root:

```powershell
python -m pip install -e ./V2_modernisation_analytics
noc-insight validate-config --config V2_modernisation_analytics/config/settings.toml
noc-insight pipeline --config V2_modernisation_analytics/config/settings.toml --input shared/data/sample/canonical_ticket_snapshot.csv --output-dir artifacts/runs/v2 --run-id v2-local-demo
```

Installation adds no third-party runtime package; it only exposes the `noc-insight` command. Without installation, set `PYTHONPATH` to `V2_modernisation_analytics/src` and run `python -m noc_insight`.

A successful run is published at `artifacts/runs/v2/<run_id>/`. Existing run directories are never overwritten.

## Pipeline stages

All Python module paths in this table are relative to `V2_modernisation_analytics/src/noc_insight/`; configuration and SQL paths are explicitly rooted where referenced.

| Stage | Main implementation | Gate/output |
|---|---|---|
| Configure | `config.py` | settings, contract and rule catalogue load or fail |
| Extract | `etl/extract.py` | source exists, parses, has required fields; manifest with SHA-256 |
| Transform | `etl/transform.py` | pure typed rules; invalid rows enter quarantine |
| Validate | `etl/validate.py` | key/domain/numeric/time/derived/lineage/privacy rules |
| Publish | `etl/load.py` | atomic curated CSV and evidence writers |
| Warehouse | `warehouse/migrate.py` | versioned migration, transactional load, FK/count validation |
| Analyse | `metrics.py` | governed KPI and grouped metric catalogue |
| Visualise | `dashboard.py` | self-contained accessible HTML and page/visual manifest |
| Orchestrate | `etl/pipeline.py` | immutable run directory, structured events, final checksums |

On a blocker/high failure, the run is renamed `<run_id>-failed`. It contains diagnostic evidence and quarantine but no successful curated/warehouse publication.

## Output contract

```text
<run_id>/
├── data/
│   ├── curated_tickets.csv
│   └── quarantine/rejected_records.csv
├── dashboard/
│   ├── index.html
│   ├── dashboard_data.json
│   └── dashboard_manifest.json
├── evidence/
│   ├── source_manifest.json
│   ├── row_reconciliation.json
│   ├── dq_results.json
│   ├── dq_summary.json
│   ├── dq_summary.csv
│   ├── curated_metrics.json
│   ├── curated_metrics.csv
│   ├── grouped_metrics.csv
│   ├── warehouse_validation.json
│   └── etl_events.jsonl
├── warehouse/noc_insight_warehouse.sqlite
├── run_manifest.json
├── manifest.json
├── release_manifest.json
└── SHA256SUMS
```

The compatibility `manifest.json` mirrors `run_manifest.json` so the independent comparator can consume V2 without importing V2 code.

## Supported analytics

The current synthetic contract supports ticket grain, UTC opened/resolved times, current lifecycle status, region/site/product/category/root cause/team/channel/tier, priority, downtime, affected customers, error rate, response/resolution/SLA duration, sentiment, and security/data-loss indicators.

V2 calculates:

- backlog and terminal resolution counts;
- SLA-eligible, met and compliance measures;
- average, P50 and P90 resolution hours;
- normalised incident severity and integer impact score;
- critical, risk and high-impact classifications;
- total/average downtime, customers affected and customer-minutes impacted; and
- groupings by priority, status, region, site, product, root cause, team and opened month.

Definitions, units, exclusions, rounding and rationale are versioned in `docs/kpi-catalogue.md` and `docs/metric-rationale.md`.

## Warehouse boundary

The SQLite warehouse is intentional for a portable, clean-machine reference. It includes date, region, site, product, priority, status, category, root-cause, team and customer-tier dimensions; one current ticket fact; derived opened/resolved event rows; and one current-run daily snapshot per ticket. It does not pretend to be a production streaming warehouse.

Migrations are hashed when applied. A changed applied migration fails. Loads are transactional and deterministic for the bounded current snapshot; reloading the same run adds no duplicate tickets/events/snapshots.

## Dashboard boundary

`src/noc_insight/dashboard.py` produces a dependency-free local HTML report with eight screens, inline SVG, keyboard/ARIA tabs, responsive layout, run/source/comparison identity and explicit synthetic-data wording. `noc-insight serve` exposes an existing generated dashboard read-only; it has no watcher, auto-rebuild or automatic data refresh. Rebuild explicitly with `noc-insight dashboard` into a separate presentation directory; never overwrite checksummed run evidence. This is not production real-time monitoring.

The authoritative Power BI build pack is under `bi/`. No empty or fabricated PBIX is supplied. Its status remains a static build specification until a real PBIX is built, parameterised, refreshed on a clean machine and reconciled.

## Testing

```powershell
python -m unittest discover -s V2_modernisation_analytics/tests -p "test_*.py" -v
```

The suite covers positive and negative transformation paths, contract/rule loading, derived fields, DQ fail-closed behaviour, metrics, migration/load/idempotency, full pipeline success/failure, dashboard accessibility/inventory and CLI behaviour.

## Operational truth

- The fixture is synthetic and deterministic.
- No external database, API, cloud service or secret is required.
- External alert delivery and production scheduling are deferred.
- Power BI Service refresh history is not claimed.
- Runtime evidence is created only by current execution under `artifacts/`.
- Example logs are never interpreted as operating history.

Read the documents in `docs/` before changing contracts, transformations, KPIs, warehouse objects or dashboard measures.
