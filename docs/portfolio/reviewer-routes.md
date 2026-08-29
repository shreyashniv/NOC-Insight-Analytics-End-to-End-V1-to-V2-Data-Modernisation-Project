# Time-boxed reviewer routes

Use the route that fits the time available. Each route begins with the visible product and moves toward progressively deeper evidence.

[Return to the portfolio tour](README.md) · [Return to the root README](../../README.md)

## Five minutes—first-sight portfolio review

1. Read the [root release summary](../../README.md#the-release-in-one-view).
2. Scan the [eight-screen dashboard gallery](../../V2_modernisation_analytics/bi/screenshots/html_reference/page_index.md).
3. View the [current implemented architecture](../diagrams/rendered/01_current_implemented_repository.png).
4. Confirm the V1, V2 and comparison identities in the [evidence index](../../EVIDENCE_INDEX.md#current-release-anchors).
5. Read the [truth boundary](../../README.md#known-boundaries-and-responsible-interpretation).

**You should leave knowing:** what the project solves, what is visibly delivered, how V1 and V2 relate, what passed, and what is not claimed.

## Fifteen minutes—analytical product review

Complete the five-minute route, then:

1. Use the [business-question map](business-question-map.md) to connect each screen to measures and decisions.
2. Read the [KPI catalogue](../../V2_modernisation_analytics/docs/kpi-catalogue.md).
3. Inspect the [fail-closed DQ flow](../diagrams/rendered/06_fail_closed_dq_alignment.png).
4. Open the [DQ summary](../../artifacts/runs/v2/v2-release-20260819-008/evidence/dq_summary.csv) and [comparison summary](../../artifacts/comparisons/cmp-b0628ba8e08ebee1/comparison_summary.md).
5. Review the [Power BI status](../../V2_modernisation_analytics/bi/STATUS.md) before treating the HTML experience as Power BI evidence.

**You should leave knowing:** how measures are defined, which decisions the bounded model supports, how quality and parity are presented, and where the visual boundary ends.

## Thirty minutes—technical and assurance review

Complete the fifteen-minute route, then:

1. Read the [V1-to-V2 alignment contract](../v1-v2/README.md) and [parity policy](../v1-v2/parity-policy.md).
2. Sample the five maintained mapping sets: [component](../v1-v2/component-mapping.csv), [schema](../v1-v2/schema-mapping.csv), [transformation](../v1-v2/transformation-mapping.csv), [KPI](../v1-v2/kpi-mapping.csv), and [dashboard](../v1-v2/dashboard-mapping.csv).
3. Inspect the [V2 architecture](../../V2_modernisation_analytics/docs/architecture.md), [warehouse design](../../V2_modernisation_analytics/docs/warehouse-model.md), and [metric rationale](../../V2_modernisation_analytics/docs/metric-rationale.md).
4. Follow the [log guide](../../logs/README.md) through V1, V2, comparison, DQ and release-verification records.
5. Confirm [row reconciliation](../../artifacts/runs/v2/v2-release-20260819-008/evidence/row_reconciliation.json), [warehouse validation](../../artifacts/runs/v2/v2-release-20260819-008/evidence/warehouse_validation.json), and [release verification](../../artifacts/release/verification/verification_summary.json).
6. Finish with [known gaps](../v1-v2/known-gaps.md), the [risk register](../governance/risk-and-issues-register.md), [provenance](../../DATA_PROVENANCE.md), and [authenticity policy](../../AUTHENTICITY.md).

**You should leave knowing:** whether the project’s business, data, engineering and evidence stories agree—and precisely which production capabilities remain outside scope.

## Reproduce rather than only inspect

From repository root:

```powershell
python scripts/run_all.py
```

The command creates a separate local-execution identity and reports its evidence paths. It does not overwrite the committed release evidence. See the [root execution guide](../../README.md#reproduce-the-release) and [operations runbook](../runbooks/operations.md) for the complete route.
