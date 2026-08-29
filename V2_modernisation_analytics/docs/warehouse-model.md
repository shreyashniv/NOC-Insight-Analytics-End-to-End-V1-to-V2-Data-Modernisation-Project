# Warehouse model

## Current bounded model

Dimensions: date, region, site, product area, priority, status, category, root cause, team and customer tier. `Unknown` members use key 0 for legitimately blank classifications such as unresolved root cause.

Facts:

- `fact_ticket`: one current row per ticket, all measures/flags, source row and V2 run lineage;
- `fact_ticket_event`: derived Opened and optional Resolved event per ticket; and
- `fact_ticket_daily_snapshot`: one current-run snapshot per ticket at the latest fixture date.

The event and snapshot facts are valid for the new synthetic contract but do not represent a multi-event production stream or historical daily accumulation.

## Integrity

Business ticket ID is unique. Every dimension reference is a foreign key. Domains and numeric bounds are SQL CHECK constraints. Event type is controlled. Fact events are unique by ticket/type and snapshots by date/ticket. Indexes support common date/region/product/priority/status/flag filters.

Migrations are ordered and hash-guarded. The current loader performs a full deterministic replacement inside one transaction; the same input produces the same business rows and adds no duplicates. The run ID remains intentionally different across executions.

## Future scale path

Incremental history needs stable event IDs, source update/delete semantics, late-arrival policy, SCD decisions, a true daily snapshot schedule and retained source watermarks. Do not extend the current derived two-event table into a false network-event feed.
