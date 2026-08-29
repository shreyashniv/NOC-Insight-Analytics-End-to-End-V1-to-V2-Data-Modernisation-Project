# V1 operational baseline

This folder preserves a small, executable, reviewable baseline against which V2
can be assessed. The original repository described a six-field operational
ticket table, basic grouped SQL, written findings, and limitations, but it did
not contain enough execution evidence to prove a historical runtime. This
implementation therefore labels itself accurately as a **declared and
reconstructed baseline**.

## Frozen scope

One SQLite table contains one row per `ticket_id` and exactly six analytical
fields:

1. `ticket_id`
2. `region`
3. `product_area`
4. `priority`
5. `downtime_minutes`
6. `customers_affected`

The baseline answers only total ticket count and grouped ticket counts by
priority, region, product area, and region/priority. Lifecycle, SLA, severity,
risk, customer, root-cause, and real-time measures belong to V2 and must not be
retroactively attributed to V1.

## Reproduce the committed baseline

Run from the repository root with Python 3.11 or later. No third-party runtime
package is required.

```powershell
python V1_operational_baseline/scripts/run_baseline.py --verify-only
python V1_operational_baseline/scripts/run_baseline.py
python -m unittest discover -s V1_operational_baseline/tests -p "test_*.py" -v
```

The first command validates the canonical source, frozen SQL, expected exports,
and manifest without writing. The second writes immutable run evidence beneath
`artifacts/runs/v1/<v1_run_id>/`. It never modifies the canonical source or
expected results.

For focused operation:

```powershell
python V1_operational_baseline/scripts/load_baseline.py --source shared/data/sample/canonical_ticket_snapshot.csv --database local/v1.sqlite3
python V1_operational_baseline/scripts/export_baseline_results.py --database local/v1.sqlite3 --output-dir local/v1-results
```

Both focused commands refuse to overwrite existing targets.

## Trust boundary

- `BASELINE_MANIFEST.json` binds the contract, canonical fixture, schema, query
  set, and expected-result bytes.
- `expected_results/` is reviewed regression truth for only this synthetic
  cohort.
- Every full run emits a source hash, result hashes, a JSONL log, and a
  `v1_run_id`.
- The independent `comparison/` layer reads V1 evidence; V1 never imports V2.

See `docs/limitations.md` before interpreting any finding.

