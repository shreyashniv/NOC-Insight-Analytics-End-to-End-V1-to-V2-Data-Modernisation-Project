# Power BI build and refresh acceptance

No PBIX is supplied because an empty or unrefreshable binary would reduce trust. `bi/` is the single authoritative build pack.

## Desktop build

1. Create a new PBIX in Power BI Desktop.
2. Recreate the `pRunRoot` text parameter and `pExpectedContractVersion` parameter defined in `bi/powerquery/NOCInsightModel.m`. `pRunRoot` is set locally to the absolute directory of one successful immutable V2 run, for example `.../artifacts/runs/v2/<v2_run_id>`; never commit the resolved personal value.
3. Import the reviewed M section from `bi/powerquery/NOCInsightModel.m`. It reads `data/curated_tickets.csv`, `manifest.json` and `evidence/dq_summary.csv` beneath `pRunRoot`; validates all 36 curated columns and transformation version; and defines staging, fact, dimension, manifest and DQ queries. It never points directly to the shared fixture or a loose CSV outside a run package.
4. Apply `bi/theme.json`, `bi/relationships.csv`, `bi/semantic-model.md` and the required sort/hide settings. Disable load for `StgTickets` after model tables are configured.
5. create only measures listed in `bi/measures.csv` using `bi/dax/measures.dax`.
6. implement pages/visuals from the catalogues and accessibility checklist.
7. export model/report inventory and screenshots; reconcile values to SQL/Python evidence.

## Verification gate

Status can become `VERIFIED` only when a reviewer records PBIX hash, Power BI Desktop version, parameter policy (not the personal resolved `pRunRoot`), source run/comparison ID, successful clean-machine refresh, page/visual/measure/relationship inventory, reference reconciliation, accessibility review and refresh duration. Two scheduled service refreshes are required only before making a scheduled-refresh claim; gateway/service configuration is not part of this portable repo.

## Prohibited shortcuts

Do not commit a zero-byte placeholder; a PBIX sourced from Downloads/OneDrive; a credential in M; a screenshot without inventory; a copied dashboard whose rights are unresolved; or a manual value that only looks consistent. Until acceptance passes, the pack remains `STATIC_BUILD_SPECIFICATION`.
