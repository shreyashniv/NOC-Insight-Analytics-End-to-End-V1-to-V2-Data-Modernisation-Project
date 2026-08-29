# Comparison runbook

Run from the repository root in a clean environment. Commands below are version-qualified; consult `comparison/README.md` if its CLI exposes a newer exact wrapper.

## Preconditions

- Python runtime supported by both implementations is available.
- The repository integrity check is green.
- `shared/data/sample/canonical_ticket_snapshot.csv`, its schema, and checksum exist.
- V1 expected results and baseline manifest are unchanged.
- V2 dependencies are installed from the repository definition.
- No artefact directory is being reused as proof for a new run.

## 1. Validate repository identity

```powershell
python tools/validate_repository.py
```

Stop on any failure. Do not bypass an integrity finding.

## 2. Install V2

```powershell
python -m pip install -e ./V2_modernisation_analytics
```

## 3. Test V1, V2, and comparison independently

```powershell
python -m unittest discover -s V1_operational_baseline/tests -p "test_*.py" -v
python -m unittest discover -s V2_modernisation_analytics/tests -p "test_*.py" -v
python -m unittest discover -s comparison/tests -p "test_*.py" -v
```

Any non-zero exit stops the comparison.

## 4. Run V1

Use the exact wrapper in `V1_operational_baseline/README.md` and write to a new `artifacts/runs/v1/<v1_run_id>/` path. Verify its manifest, expected-result status, exported CSVs, and checksums before proceeding.

## 5. Run V2

Choose a new run ID for this execution. Never use a shared fixed review/CI ID as retained evidence and never delete an earlier run to reuse its name.

```powershell
$V2RunId = 'v2-review-<UTC-or-unique-suffix>'
$V2RunDir = Join-Path 'artifacts/runs/v2' $V2RunId
if (Test-Path -LiteralPath $V2RunDir) { throw "Run directory already exists: $V2RunDir" }
python -m noc_insight pipeline --config V2_modernisation_analytics/config/settings.toml --input shared/data/sample/canonical_ticket_snapshot.csv --output-dir artifacts/runs/v2 --run-id $V2RunId
if ($LASTEXITCODE -ne 0) { throw 'V2 run failed.' }
```

Verify `$V2RunDir/manifest.json`, source/config hashes, row counts, DQ summary, curated header, dashboard/warehouse status and output checksums before comparison.

## 6. Generate current dashboard evidence

```powershell
python -m noc_insight dashboard --input "$V2RunDir/data/curated_tickets.csv" --output-dir artifacts/release/dashboard-preview --run-manifest "$V2RunDir/run_manifest.json"
```

This pre-comparison preview is separate from immutable V2 evidence and from the unbuilt Power BI specification. After comparison, run `scripts/build_release_dashboard.py` with the selected V2 and comparison directories to bind the final comparison identity.

## 7. Run comparison

Use the comparison CLI documented by `comparison/README.md`, passing the exact new V1 evidence directory, `$V2RunDir`, `comparison/config/parity.yaml`, and the comparison output root. The comparator creates a new immutable `artifacts/comparisons/<comparison_id>/`; it refuses an existing target. Do not compare working-memory objects or import V2 rule functions.

## 8. Review output

Confirm:

- input and version identities;
- mapping coverage;
- source/V1/V2 population counts;
- missing and extra ticket IDs;
- shared-field mismatches;
- total and grouped parity;
- independent V2-only KPI checks;
- intended-difference decision IDs;
- Power BI status (`NOT_APPLICABLE` until real build evidence exists);
- overall status and checksums.

## Failure handling

Preserve diagnostic evidence in the failed output directory, correct the cause, and run again with a new identity. Never edit generated evidence to pass. Never copy sample logs into artefacts. An unexplained mismatch, missing file, checksum error, or missing decision remains failed.

## Release selection

Only a successful, checksummed, non-sensitive comparison summary may be selected for release. Raw local artefacts remain ignored unless the release policy explicitly includes a small safe evidence set.
