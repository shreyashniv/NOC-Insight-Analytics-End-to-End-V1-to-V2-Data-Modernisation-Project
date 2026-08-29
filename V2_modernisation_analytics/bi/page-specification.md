# Report page specification

The authoritative machine-readable specifications are `pages.csv` and `visuals.csv`. They define eight current synthetic pages, stable IDs, measures, filters, interaction/accessibility text, tests, and limitations.

## Shared layout contract

- 16:9 canvas; title and one-line purpose at top.
- Persistent left/top navigation in the order P01–P08.
- Visible current filter summary and reset action.
- Run/source/synthetic-data disclosure on every page or in a persistent report header.
- Page-specific KPI cards before diagnostic charts and safe detail.
- Units and rate denominators are written in titles/subtitles/tooltips.
- No more visuals than `visuals.csv`; remove decoration that does not answer a question.

## Current pages

P01 Executive Overview; P02 Volume & Backlog; P03 Priority & Severity; P04 Region & Site; P05 Product & Root Cause; P06 SLA & Lifecycle; P07 Risk & Critical; P08 Data Quality & V1-to-V2 Comparison.

`Lifecycle` is bounded ticket status and resolution-duration analysis for the synthetic fixture. Event transitions/reopen sequences are blocked. “Region & Site” contains ticket groupings and does not imply device/network telemetry. P08 displays missing evidence as `Not supplied`.

## Explicitly absent pages

Production live operations, device/network telemetry, event transitions, daily backlog snapshots, external alert delivery, forecasting, anomaly detection, and predictive breach risk are not current pages. They require separate governed sources and evidence.
