# Migration decisions

This summary links migration choices to full records under `../governance/adrs/`.

| Decision | Status | Choice | Consequence |
|---|---|---|---|
| ADR-001 | Accepted | Exact authoritative V1 and V2 top-level boundaries; shared governance at root | No archive or unversioned active implementation competes |
| ADR-002 | Accepted | One checksummed synthetic canonical fixture for both versions | Comparison cannot use privately modified inputs |
| ADR-003 | Accepted | Independent comparison reads exported results and does not reuse V2 rules | A self-confirming comparison is prevented |
| ADR-004 | Accepted | Replace informal reviewed derivations with explicit V2 2.0.0 rules recorded as intended corrections | Formula, boundary, mapping, and migration evidence are mandatory |
| ADR-005 | Accepted | Fail closed on contract, blocker DQ, publication, or evidence failure | Partial output cannot be presented as a successful run |
| ADR-006 | Accepted | Ship HTML dashboard now and a portable Power BI build pack; do not fabricate PBIX | Executable current reporting remains available while BI evidence stays honest |
| ADR-007 | Accepted | Warehouse supports bounded current dimensions, derived opened/resolved events, and one current-run snapshot | No historical-feed, transition, or repeated-snapshot claim is made |
| ADR-008 | Accepted | History-dependent lifecycle/SLA/time/site expansion is `BLOCKED_MISSING_DATA` | Current-snapshot SLA/site/backlog views remain verified; historical features need governed history |
| ADR-009 | Accepted | Separate integrity, V1, V2, mapping/comparison, and release gates | A green gate has a clear meaning and broken checks block work |

## Retained behaviour

V1 ticket identity, region, product area, priority, downtime, customers affected, counts, and grouped counts remain the baseline reference. V2 normalisation is allowed only where explicit and must preserve shared analytical meaning.

## Intended V2 extensions

V2 validates the full source contract; computes bounded incident severity, rounded impact score, high-impact, critical, risk, and ticket-level SLA indicators; emits structured evidence; supports quarantine; provides current-snapshot dashboarding; and offers a bounded warehouse reference. These are not presented as V1 parity metrics.

## Deliberate retirements

All 23 governed source fields are intentionally published into the mapped 36-column curated contract. Any future field requires provenance, contract, DQ, KPI, mapping, and decision updates rather than an undocumented extension.

## Blocked changes

No transition/status history, SLA pause policy, site exposure denominator, or retained snapshot history is inferred from current ticket rows. Current timestamps, status, ticket-target SLA, and site are published only as synthetic current-snapshot evidence. No prediction, anomaly detection, or scheduled Power BI Service claim is made without real implementation and evidence.
