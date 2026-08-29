# Independent V1-to-V2 comparison

This package proves the relationship between a completed V1 run and a completed
V2 run. It is intentionally outside both implementations: it imports neither
V1 nor V2 business logic and recalculates the retained KPI set directly from
their exported ticket rows.

## Required inputs

- A completed V1 run containing `manifest.json`, `SHA256SUMS`, and
  `data/tickets_projection.csv`.
- A completed V2 run containing `manifest.json` (or `run_manifest.json`) and
  `data/curated_tickets.csv` (recognised alternatives are documented by
  `--help`).
- The versioned parity configuration and approved-difference register here.
- The five mapping CSV files under `docs/v1-v2/`.

Both run manifests must report success and must identify the same canonical
source hash. A checksum file, when present, is verified before comparison.

## Run

From the repository root:

```powershell
python comparison/scripts/run_comparison.py `
  --v1-run-dir artifacts/runs/v1/<v1_run_id> `
  --v2-run-dir artifacts/runs/v2/<v2_run_id>
```

Optional explicit row paths can be supplied with `--v1-rows` and `--v2-rows`.
The command writes a new immutable directory under
`artifacts/comparisons/<comparison_id>/` containing:

- individual machine-readable `PAR-001` through `PAR-010` result files;
- source/cohort, grain, population, six-field, KPI, intended-correction,
  classification-transition, dashboard, and component-treatment evidence;
- safe affected-ticket IDs for changed classifications and mapping-file health;
- evaluated approved differences;
- a machine-readable ten-rule summary, comparison manifest, and
  human-readable summary;
- a structured JSONL log and complete checksums.

The exit code is zero only when all ten rules pass, including governed
not-applicable results, or an exact unexpired approval covers a quantified
difference. A broad wildcard approval is not accepted.

## Rule boundary

Exact parity applies to ticket IDs, categorical shared fields, integer counts,
and the retained grouped KPI set. `downtime_minutes` is compared numerically
with the tiny representation tolerance declared in `config/parity.yaml`; this
does not authorise a business difference. V2-only lifecycle, SLA, severity,
risk, impact, or dashboard measures are reported through the mapping documents,
not mislabelled as failed V1 parity. Intended corrections are evaluated
separately with their decision record, both old and new values, transition
matrix, and safe affected IDs. Blocked conditional extensions are marked
`NOT_APPLICABLE` and excluded from retained-parity totals. PAR-009 checks the
current executable HTML dashboard inventory separately from the honest Power BI
`STATIC_BUILD_SPECIFICATION`; it does not claim that a PBIX exists.
