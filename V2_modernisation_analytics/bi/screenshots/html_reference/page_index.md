# Premium eight-screen control-room gallery

This is the visual decision tour for V2 run `v2-release-20260819-008` and comparison `cmp-b0628ba8e08ebee1`. Each image is a browser capture from the verified executable HTML dashboard.

The images are **HTML analytical-dashboard captures and Power BI page-design previews**. They were not exported from Power BI Desktop and do not prove a PBIX refresh, production connection or real-time monitoring. The [visual manifest](visual_manifest.csv) provides the exact identity, dimensions and SHA-256 for every file.

## 1. Executive Overview

**Decision question:** Where is operational pressure concentrated?

Start here for portfolio size, resolved work, backlog, SLA compliance, critical and high-impact signals. The status donut, priority-by-lifecycle heat matrix and observed impact scatter describe this bounded cohort without implying a historical trend.

![Executive Overview control-room capture](01_executive_overview.png)

## 2. Volume and Backlog

**Decision question:** Is observed demand converting into resolved work?

Review opened, resolved and backlog volumes, lifecycle mix, P90 resolution time and the observed weekday opening cadence for this bounded cohort. The lifecycle donut and weekday heat matrix describe only the fixed fixture; they do not establish trend, seasonality or a normal operating pattern.

![Volume and Backlog control-room capture](02_volume_and_backlog.png)

## 3. Priority and Severity

**Decision question:** How much of the portfolio needs faster attention?

Review the P1/P2 exposure, average severity, high-impact count, priority donut and governed 0–100 severity heat matrix without treating priority and severity as the same measure.

![Priority and Severity control-room capture](03_priority_and_severity.png)

## 4. Region and Site

**Decision question:** Where is workload distributed?

Review regional concentration, customer exposure and the complete 16-site heat matrix. Every governed site remains visible; there is no hidden Top-N suppression and no unsupported geographic map.

![Region and Site control-room capture](04_region_and_site.png)

## 5. Product and Root Cause

**Decision question:** Which services and causes dominate the workload?

Review represented product areas, classified causes and downtime through the product Pareto and root-cause lollipop. The `Not supplied` root-cause category remains visible rather than being silently reassigned.

![Product and Root Cause control-room capture](05_product_and_root_cause.png)

## 6. SLA and Lifecycle

**Decision question:** How reliably is work completed within target?

Review SLA eligibility and attainment through the double ring, then inspect the per-ticket SLA target ratio strip and average/P50/P90 resolution time. Unresolved tickets stay outside the SLA attainment denominator.

![SLA and Lifecycle control-room capture](06_sla_and_lifecycle.png)

## 7. Risk and Critical

**Decision question:** Which governed signals indicate material exposure?

Review the ticket-level impact/risk scatter alongside critical, risk, high-impact and sensitive-event flags. The graphic exposes governed relationships in the synthetic snapshot; it is not a probability model or causal claim.

![Risk and Critical control-room capture](07_risk_and_critical.png)

## 8. Data Quality and V1-to-V2 Comparison

**Decision question:** Can this analytical result be trusted and reproduced?

Finish with the DQ radial, segmented V1-to-V2 parity bar, comparison inventory and source-lineage evidence. Passed, failed, not-applicable and not-evaluated states remain distinct; missing evidence is never converted to PASS.

![Data Quality and V1-to-V2 Comparison control-room capture](08_data_quality_and_v1_v2_comparison.png)

For the executable static report, open [the release dashboard](../../../../artifacts/release/dashboard/index.html). For the evidence boundary and future PBIX requirements, return to the [screenshot evidence guide](../README.md).
