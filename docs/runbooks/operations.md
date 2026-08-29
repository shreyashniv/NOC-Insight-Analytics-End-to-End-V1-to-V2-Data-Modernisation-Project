# Operations and recovery runbook

This portfolio repository is batch-oriented. Commands are run from repository root. Never “repair” a generated evidence file by hand.

## Clean-start validation

1. Use a clean clone/worktree and supported Python.
2. Confirm no secrets, personal paths, untracked input substitution, or reused artefact path.
3. Run `python tools/validate_repository.py`.
4. Install V2 with `python -m pip install -e ./V2_modernisation_analytics`.
5. Run V1, V2, and comparison `unittest` suites.
6. Verify the shared fixture checksum before execution.
7. Run V1 and V2 to separate run-specific directories.
8. Compare their exported evidence independently.

## V2 routine run

```powershell
python -m noc_insight pipeline --config V2_modernisation_analytics/config/settings.toml --input shared/data/sample/canonical_ticket_snapshot.csv --output-dir artifacts/runs/v2 --run-id operations-check
python -m noc_insight dashboard --input artifacts/runs/v2/operations-check/data/curated_tickets.csv --output-dir artifacts/release/dashboard-preview --run-manifest artifacts/runs/v2/operations-check/run_manifest.json
```

For retained evidence, use a unique run ID. Check manifest status, source/config hash, input/valid/rejected/output counts, blocker rules, curated header, read-back, and checksums. Build a comparison-aware dashboard only after parity succeeds, using `scripts/build_release_dashboard.py` and a separate `artifacts/release/` output.

`noc-insight serve` only serves an already-built directory read-only on the configured local interface. It does not watch the curated CSV, rebuild the dashboard, rerun V2, or refresh automatically. After new V2/comparison evidence exists, stop serving, run the explicit dashboard build into a separate presentation directory, and start the server again. Immutable run evidence is never rebuilt in place.

## Pipeline failure triage

1. Preserve the failed manifest, DQ report, and safe diagnostic log.
2. Identify the first blocker by rule/stage, not the last stack trace alone.
3. Classify: source identity, schema, type/domain, duplicate, derived-rule, write/read-back, environment, or code defect.
4. Compare the failing source/config/code identity with last-known-good evidence.
5. Correct the upstream source or governed implementation. Do not weaken a rule merely to pass.
6. Add a regression test for a defect.
7. Rerun under a new run ID and retain the previous failure diagnosis where policy permits.

## Data-quality incident

- **Blocker:** stop publication immediately.
- **High/publication rule:** stop release; owner decision required.
- **Warning:** publish only if policy permits and the limitation appears in evidence.

Record rule ID, affected count/percentage, safe sample identifiers, source/run identity, owner, action, decision/exception, retest, and residual risk. Exceptions have expiry and cannot suppress contract/key/formula integrity silently.

## Comparison mismatch

1. Verify same input SHA-256 and row population.
2. Verify manifests and mapping/parity versions.
3. Inspect missing/extra IDs before field/KPI differences.
4. Check normalisation, type/unit, rounding, null, and category-domain policies.
5. Recalculate with the independent reference path.
6. If the change is intentional, create/approve a decision and update mappings/tests; do not edit the comparison result.
7. Run a new comparison ID.

## Rollback

Code rollback means creating a new corrective commit or reverting the identified change—not rewriting published evidence. Restore last-known-good version/config/contract, execute a new full run, verify its evidence, then switch consumers. Preserve release and incident records. Never point a report at stale output without displaying its run identity.

## Credential or sensitive-data incident

1. Revoke/rotate immediately and restrict access.
2. Preserve minimal private evidence without reproducing the secret.
3. Remove current-tree exposure; assess history/cache/artifact/log exposure.
4. Determine affected services/data and notify through approved private routes.
5. Add a prevention control and security record.
6. Release a clean version only after scanning and review.

## Power BI desktop build/refresh

1. Confirm `V2_modernisation_analytics/bi/STATUS.md` and use the catalogue/build guide.
2. Build or open the real PBIX; set the portable data-root parameter.
3. Refresh from a successful V2 run only.
4. Verify query errors, row count, types, relationships, hidden fields, measures, pages, filters, titles, units, accessibility, and performance.
5. Export governed KPI values and reconcile against Python/comparison evidence for the same run.
6. Update exact inventories and current screenshots.
7. If any required check fails, retain `STATIC_BUILD_SPECIFICATION` or failed-build status; do not call the report complete.

## Power BI Service failure

Applicable only after genuine deployment. Check credentials/gateway, source path, capacity, query schema, refresh history, and dataset parameters. Never invent scheduled-refresh history. Escalate repeated failures according to the registered service owner/SLA.

## Evidence retention

Local `artifacts/` is normally ignored. CI evidence uses explicit retention. A release includes only the small approved, checksummed, non-sensitive set. Example logs are never promoted. Deletion follows the repository retention policy and should not erase published release identity.
