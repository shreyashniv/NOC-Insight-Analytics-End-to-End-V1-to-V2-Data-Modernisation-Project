# Data-contract change log

This is a forward-only register. Never rewrite an old entry to make a breaking change look compatible.

## Compatibility classes

- `PATCH`: clarification or constraint correction with no valid-consumer break.
- `MINOR`: optional additive field or capability.
- `MAJOR`: removal, rename, type/unit/grain/nullability/meaning change, or new mandatory field.
- `BLOCKED`: requested capability lacks governed source data.

| Change ID | Date | Contract | From | To | Class | Change | Mapping impact | Migration/test evidence | Decision | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| DCC-001 | 2026-08-18 | Shared ticket source | Unversioned reviewed CSV | `tickets-source-v2.0.0` | MAJOR | Establish explicit 23-field synthetic source contract and checksum | SCH-001..SCH-023 | schema positive/negative fixtures | ADR-002 | ACCEPTED |
| DCC-002 | 2026-08-18 | V1 baseline | Informal six fields | `v1-ticket-v1` | MAJOR | Freeze six-field grain/types/queries/expected results | Shared rows in schema mapping | V1 regression suite and manifest | ADR-001 | ACCEPTED |
| DCC-003 | 2026-08-18 | V2 curated | Informal output | `noc-ticket-curated-v2` 2.0.0 | MAJOR | Establish exact 36-column curated projection, including 23 governed source fields and 13 derived/lineage fields | SCH-001..SCH-036; TRN-001..TRN-021 | contract/read-back/independent rule tests | ADR-004 | ACCEPTED |
| DCC-004 | 2026-08-18 | Run evidence | Demonstration logs | `run-manifest-v1` | MAJOR | Require identity times hashes rules counts status outputs checksums | CMP-015; TRN-017..TRN-018 | manifest schema and failure tests | ADR-005 | ACCEPTED |
| DCC-005 | 2026-08-18 | Future lifecycle | None | None | BLOCKED | Request ordered transition/reopen history and retained daily-snapshot analytics | Future mappings only | Ordered event IDs and representative snapshot history are absent | ADR-008 | BLOCKED_MISSING_DATA |
| DCC-006 | 2026-08-18 | Future enterprise SLA | None | None | BLOCKED | Extend implemented ticket-target compliance with pause-calendar and effective-dated-policy analytics | Future KPI/dashboard rows | Pause calendars, policy versions, and eligibility history are absent | ADR-008 | BLOCKED_MISSING_DATA |

## Required fields for a new entry

Proposer, owner, affected consumers, old/new examples, compatibility class, schema and semantic delta, defaults/nulls, security/privacy impact, backfill, mapping rows, tests, decision ID, rollout, rollback, and release version.

## Change gate

A contract version cannot be released until its schema, fixtures, parser/producer, DQ rules, mappings, migration note, tests, documentation, and downstream BI/SQL impact all agree.
