# Power BI build, refresh, and test guide

No test below may be marked passed until a real PBIX has been built and inspected. Typed statements in this document are not evidence.

## Build prerequisites

1. Run all repository tests and produce a successful V2 run.
2. Verify `manifest.json` reports `PASS`, `synthetic_data_only=true`, the expected source SHA-256, zero rejected rows, and passing DQ/warehouse/dashboard gates.
3. Use a supported Power BI Desktop version and record its exact version.
4. Create a new report; import `theme.json`.
5. Create parameter/query members from `powerquery/NOCInsightModel.m` and set local `pRunRoot`.
6. Disable load for `Stg Tickets`; configure tables/relationships/sorts/hiding from `semantic-model.md`.
7. Add only explicit measures from `dax/measures.dax`.
8. Build only catalogue rows marked `STATIC_BUILD_SPECIFICATION`; leave `DEFERRED` rows absent until their governed source and acceptance evidence exist.

## Required clean-refresh tests

| Test | Method | Pass condition | Required evidence |
|---|---|---|---|
| BI-REF-001 | Refresh from a clean local clone/run path | No query or privacy-level error | Desktop version; start/end UTC; duration; status; run ID |
| BI-REF-002 | Change `pRunRoot` to a nonexistent directory | Refresh fails clearly; no stale success claim | Error capture without private path |
| BI-REF-003 | Point to failed/incomplete run | Contract/manifest gate prevents release | Safe failure evidence |
| BI-REF-004 | Change expected contract version | Query blocks incompatible data | Error evidence |
| BI-REF-005 | Validate row/table relationship counts | Fact count is 32 for canonical run; every required key resolves | Model inventory export |
| BI-REF-006 | Set `pExpectedSyntheticOnly=false` or use a manifest without `synthetic_data_only=true` | Refresh fails; the portfolio report cannot accept ambiguous/non-synthetic input | Safe error capture and parameter inventory |

## KPI and group reconciliation

Export each current DAX measure under no filters and compare it with the same `v2_run_id` metrics output. Counts require exact equality; decimals use `measures.csv` tolerance. Repeat grouped counts for priority, region, product area, status, site, root cause, owning team, and opened month. Retained total/priority/region/product results must also agree with the independent V1 comparison.

Any unexplained difference fails the report. Do not “fix” DAX by typing expected constants.

## Visual and interaction tests

- Catalogue has exactly eight page IDs and every `visual_id` appears once.
- All titles, labels, units, denominator notes, filter context, run/source identity, and synthetic limitation text are visible.
- Slicers cross-filter only as catalogued; reset returns the verified unfiltered totals.
- Drill/detail exposes only whitelisted synthetic fields.
- Priority/status/month/resolution-band/severity-band sorting is governed rather than alphabetical.
- Risk indicators may overlap and are not presented as exclusive categories.
- The deferred comparison visual remains absent until a governed M-backed source exists; any placeholder says `Not supplied`, never `PASS`.
- There is no unsupported transition, device telemetry, production live, or predictive page.

## Accessibility

- Use a logical tab order and meaningful visual titles/alt text from `visuals.csv`.
- Verify keyboard navigation, focus visibility, colour contrast, non-colour status cues, zoom, and screen-reader labels.
- Avoid relying on red/green alone. Test the imported theme and any conditional formatting.
- Mark decorative objects as decorative; do not duplicate spoken content unnecessarily.

## Performance

Use Performance Analyzer after a clean refresh and representative slicer changes. Record each visual duration, identify the slowest visual/query, and review unnecessary interactions/high-cardinality fields. For this 32-row fixture, unexplained multi-second visuals fail review even if the total remains technically usable.

## Security and portability

Inspect data-source settings and report metadata for personal absolute paths, credentials, machine names, hidden imported data, and unsupported connectors. The source-controlled parameter example is not replaced with a personal value. RLS is `NOT_APPLICABLE` for this public synthetic local report; no empty decorative roles.

## Release evidence checklist

- PBIX file and SHA-256;
- Power BI Desktop version and PBIX/report version;
- `v2_run_id`, source SHA-256, parameter names, refresh result and timing;
- exact pages/visuals/measures/model inventory;
- exported unfiltered and grouped DAX results with reconciliation output;
- accessibility and performance results;
- current screenshots with run/report identity;
- limitations and any accepted exceptions/decision IDs; and
- reviewer/approval UTC record.

Only after every required item passes may `STATUS.md` move the PBIX and Desktop refresh rows to `VERIFIED`.

## Power BI Service (conditional)

Service deployment, gateway, credentials, workspace ownership, scheduled refresh, RLS, alerting, and deployment pipeline tests are `DEFERRED`. Require them only after a genuine tenant deployment decision. Never create demonstration refresh history.
