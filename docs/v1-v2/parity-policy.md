# V1-to-V2 parity policy

## Purpose

Parity means preserving agreed analytical meaning—not forcing every V2 field to look like V1. Shared results must match exactly or within an explicitly approved numeric tolerance. V2-only extensions must match their own independent reference logic.

## Identity gate

Comparison stops before execution unless it can verify:

- repository/code versions;
- V1 baseline manifest and expected-result identity;
- V2 configuration and rule versions;
- mapping and parity-policy versions;
- source JSON Schema, SHA-256, row count, and header; and
- unique `v1_run_id`, `v2_run_id`, and `comparison_id`.

## Required parity

The following are exact shared checks for the canonical fixture:

1. valid source population and distinct `ticket_id` count;
2. row identity coverage with no unexplained additions or losses;
3. shared field values: `ticket_id`, `region`, `product_area`, `priority`, `downtime_min`, and `customers_affected` after documented normalisation;
4. total tickets;
5. counts by priority;
6. counts by region;
7. counts by product area; and
8. counts by region and priority.

Numeric serialisation may use the tolerance declared per KPI only where exact binary/decimal representation makes it necessary. Counts and Boolean results have zero tolerance.

## V2 extension validation

`incident_severity`, `impact_score`, `high_impact_flag`, `critical_flag`, `risk_flag`, and `sla_met_flag` have no V1 parity expectation. They must instead pass independent formula/truth-table recalculation, boundary tests, DQ checks, and KPI reconciliation.

## Approved difference protocol

An intended difference needs:

- a stable decision ID;
- old and new definitions;
- reason and user impact;
- affected schema/transformation/KPI/dashboard mappings;
- test and migration evidence;
- owner and approval date; and
- rollback or re-baselining method.

The comparison output reports the decision ID and `APPROVED_INTENDED_DIFFERENCE`; it never silently converts a mismatch to pass.

## Failure semantics

Any missing source, manifest, result file, checksum, mapping row, decision, KPI result, or required test is a failure—not a skip. A failed comparison may publish diagnostic evidence but must not publish a success summary or release package.

## Power BI applicability

Power BI reconciliation is `NOT_APPLICABLE` while no real PBIX exists. After build, it becomes required: exported DAX results, refresh identity, page and measure inventories, data source parameters, and screenshots must correspond to the same `v2_run_id`. Power BI Service history remains optional unless the service is genuinely configured.

## Re-baselining V1

V1 analytical meaning is frozen. Re-baselining requires a dedicated decision, old/new expected results, migration explanation, all comparison changes, and maintainer approval. Portability or security corrections that do not alter results are documented as non-semantic changes.
