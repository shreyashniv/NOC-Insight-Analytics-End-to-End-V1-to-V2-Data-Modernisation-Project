# Authenticity and evidence policy

This file defines what the repository may call "implemented", "verified", "sample", and "planned".

## Evidence classes

| Label | Meaning | May support a completion claim? |
|---|---|---:|
| `CURRENT_MACHINE_EVIDENCE` | Produced by an executable command from the identified source, code, configuration, and environment | Yes, within its recorded scope |
| `HUMAN_REVIEWED_DECISION` | A dated governance decision with owner, rationale, and consequences | Yes, for the decision only |
| `STATIC_BUILD_SPECIFICATION` | Portable design material that still requires assembly or execution in another tool | No; it proves design readiness, not a built runtime artefact |
| `SAMPLE_NON_RUNTIME` | A safe format example that was not emitted by a real run | No |
| `HISTORICAL_SOURCE_EVIDENCE` | Preserved original evidence with traceable origin and no altered meaning | Only for the historical claim described |
| `PLANNED` | Approved future work with no current implementation evidence | No |
| `BLOCKED_MISSING_DATA` | Cannot be implemented honestly because required source fields or history do not exist | No |
| `NOT_APPLICABLE` | Deliberately outside the current scope with a recorded reason | No |

## Non-negotiable rules

- A green badge is evidence only when its workflow invokes real checks and fails on a broken check.
- A Mermaid diagram describes either the current implementation or an explicitly labelled future state; it is not runtime proof.
- Files under `examples/sample_logs_only/` are never copied into `artifacts/` or described as run history.
- The Power BI folder is a portable build pack. Until a real report is built, refreshed, tested, and catalogued, this repository must not claim to contain a finished PBIX.
- V1 is a declared and reproducible analytical baseline. It is not described as a proven historical production system unless separate evidence establishes that fact.
- Lifecycle, timestamp, status, site, root-cause, and ticket-level SLA fields in the new 32-row deterministic fixture are valid **synthetic V2 extensions**. They may be `VERIFIED` only when the implemented pipeline, DQ, KPI, dashboard, and comparison evidence pass for that fixture. They do not prove real production performance or telemetry.
- Event-transition history, daily snapshots, SLA pause calendars, device/network telemetry, production ingestion, streaming/real-time operation, external alert delivery, forecasting, and Power BI Service refresh remain `DEFERRED` or `BLOCKED_MISSING_DATA` as specified in the mappings.
- Only machine-generated files from the current command may be placed under `artifacts/runs/` or `artifacts/comparisons/`.

## Minimum identity for evidence

Every run or comparison evidence package must identify the repository commit, source SHA-256, configuration hash, code version, dependency/runtime version, UTC start and end time, status, output checksums, and the corresponding `v1_run_id`, `v2_run_id`, or `comparison_id`.
