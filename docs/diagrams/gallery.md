# Architecture and evidence gallery

Use this gallery when Mermaid rendering is unavailable or when reviewing the
repository as a portfolio. The [authoritative Mermaid source](README.md)
explains every boundary; [render_manifest.csv](render_manifest.csv) binds that
source to each PNG and SVG. These are `STATIC_DOCUMENTATION`, never runtime
proof.

## Choose a review route

| If you want to understand… | Start here | Then inspect |
|---|---|---|
| What actually runs today | [DIA-01](#dia-01--current-implemented-repository) | DIA-04, DIA-06, DIA-09 |
| How V1 and V2 are independently compared | [DIA-03](#dia-03--v1-v2-and-independent-comparison) | DIA-06, DIA-09 |
| What is current versus planned or blocked | [DIA-02](#dia-02--target-production-architecture) | DIA-05, DIA-08, DIA-10 |
| Which gates protect publication and release | [DIA-07](#dia-07--ci-and-release-gates) | DIA-06, DIA-11 |
| What a real Power BI implementation still requires | [DIA-10](#dia-10--power-bi-build-and-evidence-path) | DIA-02, DIA-08 |

**Visual legend:** green = current implemented; blue = independently verified;
purple = static specification; amber = planned/deferred; red = blocked,
failed, or withheld. ER diagrams use one palette per scope and state their
boundary in the heading.

## DIA-01 · Current implemented repository

**Status focus:** current implemented + independent verification  
**Reviewer takeaway:** one governed synthetic source feeds explicit V1 and V2
boundaries before a separate comparator publishes checksummed evidence.

![Current implemented repository](rendered/01_current_implemented_repository.png)

[Source](README.md#1-current-implemented-repository) ·
[Scalable SVG](rendered/01_current_implemented_repository.svg) ·
[PNG](rendered/01_current_implemented_repository.png)

## DIA-02 · Target production architecture

**Status focus:** current, static specification, planned, and blocked  
**Reviewer takeaway:** the implemented synthetic batch reference is separated
visually from the future production platform and its missing source contracts.

![Target production architecture](rendered/02_target_production_architecture.png)

[Source](README.md#2-target-production-architecture--deferred-expansion) ·
[Scalable SVG](rendered/02_target_production_architecture.svg) ·
[PNG](rendered/02_target_production_architecture.png)

## DIA-03 · V1, V2, and independent comparison

**Status focus:** current execution + independently verified comparison +
conditional Power BI evidence  
**Reviewer takeaway:** exported evidence crosses the comparison boundary; V2
transformation code is not reused as its own proof.

![V1 V2 and comparison sequence](rendered/03_v1_v2_comparison_sequence.png)

[Source](README.md#3-v1-v2-and-independent-comparison-sequence) ·
[Scalable SVG](rendered/03_v1_v2_comparison_sequence.svg) ·
[PNG](rendered/03_v1_v2_comparison_sequence.png)

## DIA-04 · Current bounded warehouse ERD

**Status focus:** current implemented  
**Reviewer takeaway:** derived opened/resolved events and one current-run
snapshot are implemented, but retained history and transitions are not.

![Current bounded warehouse ERD](rendered/04_current_ticket_grain_erd.png)

[Source](README.md#4-current-bounded-warehouse-erd) ·
[Scalable SVG](rendered/04_current_ticket_grain_erd.svg) ·
[PNG](rendered/04_current_ticket_grain_erd.png)

## DIA-05 · Future retained-history and telemetry ERD

**Status focus:** planned model + `BLOCKED_MISSING_DATA` inputs  
**Reviewer takeaway:** event sequence, daily history, device inventory, and
network observations remain conceptual until governed sources exist.

![Future retained history and telemetry ERD](rendered/05_future_event_snapshot_telemetry_erd.png)

[Source](README.md#5-future-retained-history-and-telemetry-erd--blocked-inputs) ·
[Scalable SVG](rendered/05_future_event_snapshot_telemetry_erd.svg) ·
[PNG](rendered/05_future_event_snapshot_telemetry_erd.png)

## DIA-06 · Fail-closed DQ and alignment

**Status focus:** current control + independent gate + withheld failure paths  
**Reviewer takeaway:** missing proof produces diagnostics, never a synthetic
`PASS` or a partially published success package.

![Fail-closed DQ and alignment flow](rendered/06_fail_closed_dq_alignment.png)

[Source](README.md#6-fail-closed-dq-and-alignment-flow) ·
[Scalable SVG](rendered/06_fail_closed_dq_alignment.svg) ·
[PNG](rendered/06_fail_closed_dq_alignment.png)

## DIA-07 · CI and release gates

**Status focus:** current implemented automation  
**Reviewer takeaway:** fresh-clone structure checks precede evidence generation;
full validation occurs only after V1, V2, and comparison evidence exists.

![CI and release gates](rendered/07_ci_gates.png)

[Source](README.md#7-ci-and-release-gates) ·
[Scalable SVG](rendered/07_ci_gates.svg) ·
[PNG](rendered/07_ci_gates.png)

## DIA-08 · Dashboard navigation and capability boundary

**Status focus:** eight current screens + planned/blocked expansion  
**Reviewer takeaway:** current-snapshot SLA and lifecycle analysis is not
misrepresented as transition history, telemetry, live operations, or prediction.

![Dashboard navigation](rendered/08_dashboard_navigation.png)

[Source](README.md#8-dashboard-navigation-and-capability-boundary) ·
[Scalable SVG](rendered/08_dashboard_navigation.svg) ·
[PNG](rendered/08_dashboard_navigation.png)

## DIA-09 · Run and comparison lifecycle

**Status focus:** current lifecycle + review + verified/failed terminal states  
**Reviewer takeaway:** every package progresses through identity, regression,
publication, comparison, approval, and immutability controls.

![Run and comparison lifecycle](rendered/09_run_comparison_lifecycle.png)

[Source](README.md#9-run-and-comparison-lifecycle) ·
[Scalable SVG](rendered/09_run_comparison_lifecycle.svg) ·
[PNG](rendered/09_run_comparison_lifecycle.png)

## DIA-10 · Power BI build and evidence path

**Status focus:** current static specification + planned genuine implementation  
**Reviewer takeaway:** a PBIX claim becomes valid only after Desktop build,
refresh, inventory, KPI reconciliation, and PBIX-bound evidence.

![Power BI build and evidence path](rendered/10_power_bi_build_evidence_path.png)

[Source](README.md#10-power-bi-build-and-evidence-path) ·
[Scalable SVG](rendered/10_power_bi_build_evidence_path.svg) ·
[PNG](rendered/10_power_bi_build_evidence_path.png)

## DIA-11 · Data-contract change control

**Status focus:** current documented governance control  
**Reviewer takeaway:** analytical meaning changes only with fixtures, negative
tests, mapping impact, an explicit decision, and a new immutable evidence identity.

![Data-contract change control](rendered/11_data_contract_change_control.png)

[Source](README.md#11-data-contract-change-control) ·
[Scalable SVG](rendered/11_data_contract_change_control.svg) ·
[PNG](rendered/11_data_contract_change_control.png)

## Integrity note

The render manifest records Mermaid CLI 11.9.0, one source SHA-256, and separate
PNG/SVG hashes for all eleven diagrams. A render is portable documentation only;
it cannot prove that a pipeline ran, a hosted workflow passed, or a PBIX exists.
