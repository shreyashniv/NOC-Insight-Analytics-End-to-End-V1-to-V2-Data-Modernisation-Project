# NOC Insight Analytics—executive portfolio tour

This page is the visual, non-technical route through the case study. It explains the problem, the analytical experience and the delivery evidence without requiring a reviewer to begin in source code.

[Return to the repository front page](../../README.md) · [Open full-screen portfolio](executive-portfolio.html) · [Dashboard gallery](../../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) · [Follow the evidence](../../EVIDENCE_INDEX.md) · [Time-boxed route](reviewer-routes.md)

> **Scope label:** every analytical value shown here comes from the committed deterministic 32-ticket synthetic fixture. The visual report is an executable local HTML dashboard. It is a Power BI design reference, not a PBIX, a Power BI Desktop capture, a live feed or a production claim.

## The case study in one sentence

**Modernise a bounded six-field NOC baseline into a governed operational analytics product—and prove, independently, that the retained business meaning survived the change.**

![Executive Overview from the verified local dashboard](../../V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png)

## Why the work has depth

The visible dashboard is only the presentation layer. Behind it is a connected chain of source contracts, synthetic-data generation, schema and transformation mappings, fail-closed data quality, quarantine, atomic publication, an analytical warehouse, governed metrics, independent parity rules, manifests, logs, checksums, release verification, governance records and documented limitations.

| Layer | What was designed and implemented | How it is reviewed |
|---|---|---|
| Business framing | Eight operational decision screens and a governed KPI catalogue | [Business-question map](business-question-map.md) |
| Data contract | 23-field synthetic source contract with deterministic generation and SHA-256 | [Shared source](../../shared/README.md) |
| V1 baseline | Six retained fields, SQLite baseline, five report outputs and frozen expectations | [V1 guide](../../V1_operational_baseline/README.md) |
| V2 pipeline | Typed transformation, 17 DQ rules, quarantine, atomic publication and run identity | [V2 guide](../../V2_modernisation_analytics/README.md) |
| Analytical model | 36 curated fields, dimensions, ticket/event/snapshot facts, views and reconciliation | [Warehouse design](../../V2_modernisation_analytics/docs/warehouse-model.md) |
| Visual experience | Eight self-contained dashboard pages with run and comparison traceability | [Complete gallery](../../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md) |
| Alignment | Five mapping sets and 10 independent parity-rule families | [V1-to-V2 contract](../v1-v2/README.md) |
| Assurance | 69 tests, 11 release gates, structured logs and checksummed evidence | [Evidence index](../../EVIDENCE_INDEX.md) |
| BI handoff | Power Query, DAX, semantic model, theme, page/visual inventory and test guides | [Power BI build pack](../../V2_modernisation_analytics/bi/README.md) |
| Responsible limits | No false production, real-time, historical, PBIX or service-deployment claims | [Authenticity policy](../../AUTHENTICITY.md) |

## The operational narrative

The dashboard follows the way an operations review naturally develops:

1. **Establish the situation**—ticket population, backlog, SLA, impact and release health.
2. **Understand demand**—volume and lifecycle state.
3. **Separate urgency from severity**—priority and governed severity are visible side by side.
4. **Locate concentration**—region and all 16 sites remain inspectable.
5. **Find service drivers**—product area and root cause are exposed without hiding “Unknown”.
6. **Assess delivery performance**—SLA eligibility, compliance, resolution distribution and ownership.
7. **Focus operational risk**—critical, risk, high-impact, security and data-loss signals.
8. **Verify the release**—DQ, V1-to-V2 parity and source identity appear inside the analytical experience.

## Complete eight-screen gallery

The release uses distinct visual forms for distinct questions: donuts for bounded composition, heat matrices for two-dimensional concentration, an impact/risk scatter for ticket-level exposure, an SLA double ring and ratio strip for denominator-aware attainment, and a DQ radial with segmented parity bar for release assurance. All encodings describe the fixed synthetic cohort; none imply a live feed, historical trend, production telemetry or Power BI execution.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/01_executive_overview.png" alt="Executive Overview dashboard screen" width="100%"></a>
      <br><strong>01 · Executive Overview</strong><br>Operating picture, ratio donuts, impact, SLA and release status.
    </td>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/02_volume_and_backlog.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/02_volume_and_backlog.png" alt="Volume and Backlog dashboard screen" width="100%"></a>
      <br><strong>02 · Volume &amp; Backlog</strong><br>Demand, terminal state and unresolved workload.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/03_priority_and_severity.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/03_priority_and_severity.png" alt="Priority and Severity dashboard screen" width="100%"></a>
      <br><strong>03 · Priority &amp; Severity</strong><br>Declared priority versus the versioned severity model.
    </td>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/04_region_and_site.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/04_region_and_site.png" alt="Region and Site dashboard screen" width="100%"></a>
      <br><strong>04 · Region &amp; Site</strong><br>Regional context and a complete site heat matrix with no hidden Top-N.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/05_product_and_root_cause.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/05_product_and_root_cause.png" alt="Product and Root Cause dashboard screen" width="100%"></a>
      <br><strong>05 · Product &amp; Root Cause</strong><br>Product-by-cause heat matrix with “Unknown” kept visible.
    </td>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/06_sla_and_lifecycle.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/06_sla_and_lifecycle.png" alt="SLA and Lifecycle dashboard screen" width="100%"></a>
      <br><strong>06 · SLA &amp; Lifecycle</strong><br>Double ring, met-to-eligible ratio strip, duration and ownership.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/07_risk_and_critical.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/07_risk_and_critical.png" alt="Risk and Critical dashboard screen" width="100%"></a>
      <br><strong>07 · Risk &amp; Critical</strong><br>Impact/risk scatter with controlled operational and sensitive-event signals.
    </td>
    <td width="50%" valign="top">
      <a href="../../V2_modernisation_analytics/bi/screenshots/html_reference/08_data_quality_and_v1_v2_comparison.png"><img src="../../V2_modernisation_analytics/bi/screenshots/html_reference/08_data_quality_and_v1_v2_comparison.png" alt="Data Quality and V1-to-V2 Comparison dashboard screen" width="100%"></a>
      <br><strong>08 · Quality &amp; V1→V2</strong><br>DQ radial, segmented parity bar, input identity and traceability.
    </td>
  </tr>
</table>

Every capture is catalogued in the [visual manifest](../../V2_modernisation_analytics/bi/screenshots/html_reference/visual_manifest.csv). The current manifest binds the eight images to `v2-release-20260819-008` and `cmp-b0628ba8e08ebee1` and records their dimensions and SHA-256 values.

## Architecture and assurance—not decoration

### Current implemented repository

![Current repository architecture](../diagrams/rendered/01_current_implemented_repository.png)

The source branches into an independently reproducible V1 path and a governed V2 path. The comparison boundary consumes exported results from both; it does not call V2 business-rule functions to approve V2.

### Fail-closed quality and publication

![Fail-closed data-quality alignment](../diagrams/rendered/06_fail_closed_dq_alignment.png)

Blocker and high-severity failures prevent publication. Failed rows go to quarantine, while curated data, warehouse outputs and dashboards appear only after the required gates succeed.

### Run and comparison lifecycle

![Run and comparison lifecycle](../diagrams/rendered/09_run_comparison_lifecycle.png)

Successful evidence is immutable and receives explicit V1, V2 and comparison identities. A new execution creates a new identity rather than rewriting the committed record.

[Browse all 11 diagrams](../diagrams/gallery.md) · [Inspect source-controlled Mermaid](../diagrams/README.md) · [Review the render manifest](../diagrams/render_manifest.csv)

## Current bounded analytical outcome

| Measure | Exact synthetic result | Analytical treatment |
|---|---:|---|
| Tickets | 32 | Unique accepted records at ticket grain |
| Resolved/closed | 24 | Terminal statuses |
| Backlog | 8 | Open or In Progress |
| SLA compliance | 66.7% | 16 met among 24 eligible terminal tickets |
| Average / P50 / P90 resolution | 12.44h / 7.92h / 26.55h | Resolved population only |
| Customers affected | 50,910 | Sum of ticket-level synthetic values |
| Total downtime | 688.5 minutes | Sum across accepted tickets |
| Critical / risk / high impact | 8 / 16 / 3 | Separate governed flags |
| DQ outcomes | 17 pass / 0 fail | Executed rules for the identified V2 run |
| V1-to-V2 checks | 288 pass / 4 not applicable / 0 fail | Results across 10 parity-rule families |

The deliberately balanced region, site, priority and product distributions make the fixture suitable for path and reconciliation testing. They do not support a claim that one real location or service is outperforming another.

## What turns a polished dashboard into a professional repository

| Professional expectation | Repository response |
|---|---|
| “Can I find the business purpose quickly?” | This portfolio route and the [business-question map](business-question-map.md) |
| “Are KPI definitions separate from visual labels?” | [Governed KPI catalogue](../../V2_modernisation_analytics/docs/kpi-catalogue.md) and mapping rows |
| “Can I trace a number back to data?” | Source and curated contracts, transformation mapping, run IDs, source hashes and evidence outputs |
| “Does bad data stop publication?” | Fail-closed DQ, quarantine, withheld publication and negative tests |
| “Did modernisation preserve old meaning?” | Independent comparison with row, KPI, schema and mapping evidence |
| “Are diagrams connected to implementation?” | Eleven named diagrams, source Mermaid, renders and a hash manifest |
| “Are logs real or examples?” | Runtime logs live with identified runs; examples are isolated and labelled `SAMPLE_NON_RUNTIME` |
| “Can another person reproduce it?” | Standard-library core, one-command orchestration, immutable run directories and runbooks |
| “Is Power BI being overstated?” | Build pack is explicit; PBIX, Desktop refresh and Service deployment remain unclaimed |
| “Are limitations visible?” | Authenticity policy, provenance, known gaps, risks and acceptance criteria are first-class documents |

## A fair reading of the project

The strongest claim this repository can make is that it is a **well-governed, portable, synthetic reference implementation**. It demonstrates analytical thinking, reproducible engineering, evidence design and responsible communication.

It must not be read as proof of enterprise scale, live NOC telemetry, historical production operation, predictive performance, a production-grade security review, a completed PBIX, or Power BI Service deployment. Those require inputs, systems, approvals and runtime evidence that are intentionally absent.

## Continue the review

- [Understand each business question, measure and limitation](business-question-map.md)
- [Choose a 5-, 15- or 30-minute review route](reviewer-routes.md)
- [Open the complete evidence index](../../EVIDENCE_INDEX.md)
- [Read the log and evidence guide](../../logs/README.md)
- [Review V1-to-V2 alignment](../v1-v2/README.md)
- [Reproduce the project](../../README.md#reproduce-the-release)
