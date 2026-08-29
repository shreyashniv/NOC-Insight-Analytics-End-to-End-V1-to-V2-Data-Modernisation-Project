# V2 operations runbook

## Pre-run

1. Use Python 3.11+ and a clean checkout.
2. Confirm the input is authorised and explicitly synthetic for this reference profile.
3. Run fixture generator `--verify`, repository validator and V2 tests.
4. Choose a unique run ID; never reuse or delete evidence to hide a failure.
5. Inspect settings, contract and DQ hashes when promoting a release.

## Execute

```powershell
python scripts/run_v2.py pipeline --config V2_modernisation_analytics/config/settings.toml --input shared/data/sample/canonical_ticket_snapshot.csv --output-dir artifacts/runs/v2 --run-id v2-<unique-id>
```

Success requires exit 0, manifest PASS, 17 executed DQ rules, zero rejected rows, warehouse PASS, zero FK violations, 32 accepted/distinct facts for the bundled fixture, dashboard page count 8 and valid SHA256SUMS.

## Failure triage

| Symptom | Action |
|---|---|
| source/config error | inspect failed manifest and event log; fix source/contract intentionally |
| rejected rows | inspect safe ticket/row IDs and reason in quarantine; do not edit curated output |
| DQ blocker/high | use rule ID and observed/expected fields; add negative regression test before fix |
| migration hash changed | create a new migration; never edit an applied migration |
| FK/count mismatch | retain failed DB/evidence, reproduce in test, fix load transaction |
| dashboard missing | verify curated file and manifest; dashboard failure makes entire run fail |
| comparison mismatch | follow root comparison runbook; do not create a blanket approval |

## Recovery

Runs are immutable and independent. Correct code/config/source in a reviewed change and run with a new ID. Do not rename a failed directory to remove `-failed`, manually change its manifest, copy successful files into it, or overwrite the prior run.

## Local dashboard service

`noc-insight serve` is a read-only static file server for a dashboard that already exists. Serve only on `127.0.0.1` by default. It does **not** watch the curated CSV, rebuild files, rerun the pipeline, refresh on change, or provide production monitoring. Stop the server before replacing its directory; rebuild explicitly with `noc-insight dashboard` or `scripts/build_release_dashboard.py` into a separate presentation directory, then start a new read-only serving process.

Do not serve an immutable checksummed run directory as a mutable workspace. Do not expose the local server to a network or add authentication/availability claims.

## Production activation checklist

Name data/system owners; approve licence/classification/retention; provision least privilege; select scheduler; define watermark/retry/deletion semantics; load-test; configure secret management; add alert destination and delivery test; build/refresh PBIX; configure Power BI gateway/service/RLS if needed; and retain two successful scheduled runs before making operational claims.
