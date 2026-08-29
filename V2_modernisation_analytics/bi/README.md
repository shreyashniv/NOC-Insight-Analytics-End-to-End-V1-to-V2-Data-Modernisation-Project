# Power BI portable build pack

**Evidence status: `STATIC_BUILD_SPECIFICATION`.** This directory contains a complete, source-controlled recipe for building the V2 Power BI report. It deliberately contains no fabricated `.pbix`. The executable current reporting artefact is the eight-screen HTML dashboard produced by the V2 pipeline.

## What is here

- `powerquery/NOCInsightModel.m` — parameterised M section with staging, dimensions, fact, and run-manifest queries.
- `dax/measures.dax` — governed explicit measures; no implicit aggregation is part of the design.
- `theme.json` — restrained accessible report theme.
- `parameters.csv` — parameter contract and environment handling.
- `pages.csv`, `visuals.csv`, and `measures.csv` — exact build catalogues and acceptance links.
- `semantic-model.md` — tables, relationships, sort behaviour, hiding, and security boundary.
- `tests/refresh-and-test-guide.md` — clean-machine build, refresh, reconciliation, accessibility, and performance tests.
- `screenshots/README.md` — separates Power BI evidence from the eight-screen HTML reference gallery.
- `screenshots/html_reference/` — verified HTML-dashboard captures used as Power BI page-design previews; explicitly not PBIX evidence.

## Build boundary

The pack reads only a successful V2 run directory. Set `pRunRoot` to an absolute local path ending in `artifacts/runs/v2/<v2_run_id>`. The query then reads `data/curated_tickets.csv` and `manifest.json`; it never points at a personal hard-coded developer path in source control.

The intended report has eight screens aligned to the executable HTML dashboard:

1. Executive Overview
2. Volume & Backlog
3. Priority & Severity
4. Region & Site
5. Product & Root Cause
6. SLA & Lifecycle
7. Risk & Critical
8. Data Quality & V1-to-V2 Comparison

All results are for a deterministic 32-row synthetic fixture. “Lifecycle” means current ticket open/resolution duration and status—not ordered event transitions. There is no production feed, real-time service, external alert, device telemetry, Power BI Service deployment, scheduled-refresh history, or row-level security requirement in the current demonstration.

## How the status becomes verified

A maintainer must build a real PBIX in Power BI Desktop, use the supplied parameter/query/model/DAX/theme/catalogues, and pass every test in `tests/refresh-and-test-guide.md`. The release evidence then records PBIX SHA-256, Desktop version, `v2_run_id`, source hash, refresh UTC/duration/status, exact page/visual/measure inventory, exported DAX results, accessibility/performance evidence, screenshots, and reconciliation against V2 Python/SQLite/comparison outputs.

Until all required evidence exists, do not add a PBIX completion badge or describe the report as implemented. Power BI Service evidence is required only after a genuine deployment is approved and configured.

The [HTML reference gallery](screenshots/html_reference/page_index.md) makes the intended eight-page analytical experience reviewable now. It is presentation evidence for the executable HTML implementation and a visual guide for the future Power BI build; it does not change the Power BI status from `STATIC_BUILD_SPECIFICATION`.
