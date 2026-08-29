# Architecture decision records

Each record is immutable after acceptance except for status/supersession links and factual corrections. A replacement gets a new ID.

## ADR-001 — authoritative V1/V2 boundaries

- **Status:** Accepted
- **Date:** 2026-08-18
- **Context:** The reviewed repository scattered substantive assets at root and duplicated V1 content under an archive. That obscured ownership and evidence.
- **Decision:** `V1_operational_baseline/` is the sole baseline authority; `V2_modernisation_analytics/` is the sole modern implementation authority. Root owns shared input, independent comparison, governance, CI, portable BI specification, and release evidence.
- **Alternatives rejected:** active archive copy; root-level third implementation; documentation-only version folders.
- **Consequences:** imports, links, workflows, mappings, and evidence paths are version-qualified. V1 meaning is frozen.
- **Verification:** repository-integrity validator and component mapping.

## ADR-002 — one canonical comparison fixture

- **Status:** Accepted
- **Context:** V1/V2 results are meaningless if each version reads a different or privately altered source.
- **Decision:** Both versions consume `shared/data/sample/canonical_ticket_snapshot.csv` after schema and SHA-256 verification. The fixture is synthetic/redistributable and small enough for deterministic CI.
- **Alternatives rejected:** separately copied fixtures; absolute local paths; unchecksummed downloads.
- **Consequences:** fixture changes are contract changes and require re-generated expected results plus decision review.
- **Verification:** source contract tests, checksums, both manifests, comparison identity gate.

## ADR-003 — independent output comparison

- **Status:** Accepted
- **Context:** Calling the same V2 functions to calculate expected V2 values can reproduce the same defect and create a false pass.
- **Decision:** Comparison reads serialised V1/V2 outputs and implements small independent reference checks. It compares population, row identities, shared fields, grouped results, KPIs, and mapping coverage.
- **Alternatives rejected:** notebook screenshot comparison; manual spreadsheet checks; shared V2 rule imports.
- **Consequences:** some deliberate duplication is accepted as an assurance control. Missing proof fails.
- **Verification:** mutation/negative tests and comparison manifest.

## ADR-004 — explicit V2 analytical rule versions

- **Status:** Accepted
- **Context:** The reviewed analysis contained useful derived fields but informal definitions could drift between notebook, CSV, SQL, and BI.
- **Decision:** Adopt explicit 2.0.0 rules: P1/P2/P3/P4 contribute 40/25/15/5 points; capped normalised downtime, customers affected, and error rate contribute 20/15/10; security and data-loss flags contribute 10/5; incident severity is capped at 100 and impact score is its rounded display companion. Critical means P1, security, or data loss. Risk means security, data loss, error rate at least 5%, or customers affected at least 5,000. High impact means severity at least 65, downtime at least 240 minutes, or customers affected at least 10,000.
- **Alternatives rejected:** hidden notebook-only formulas; unversioned thresholds; calling payment impact “risk” without approval.
- **Consequences:** Fixed thresholds are versioned synthetic-training assumptions, not operational truth. Production use requires owner calibration and sensitivity evidence.
- **Verification:** truth tables, boundary tests, full-column independent recalculation, KPI reconciliation.

## ADR-005 — fail-closed publication

- **Status:** Accepted
- **Context:** A partial curated file or hand-written success log can mislead a reviewer after a failed run.
- **Decision:** Contract, blocker DQ, transformation reconciliation, or publication failure prevents success output. Work is staged, validated/read back, and committed transactionally. Diagnostics may be preserved with failed status.
- **Alternatives rejected:** best-effort success; warning-only required rules; overwriting last-known-good output.
- **Consequences:** users fix or explicitly govern exceptions; they cannot silently continue.
- **Verification:** deliberate missing-column, duplicate, invalid-domain, formula, and write-failure tests.

## ADR-006 — honest reporting layers

- **Status:** Accepted
- **Context:** A complete PBIX cannot be reliably fabricated as plain repository text, but reviewers still need executable current reporting and professional BI design.
- **Decision:** V2 generates a portable HTML dashboard. `V2_modernisation_analytics/bi/` contains governed M, DAX, theme, catalogues, build/refresh/test guidance. It is labelled `STATIC_BUILD_SPECIFICATION` until a real PBIX is built and verified.
- **Alternatives rejected:** empty/fake PBIX; screenshots presented as refresh proof; postponing all reporting.
- **Consequences:** adding a PBIX triggers catalogue, refresh, accessibility, performance, data-source, and KPI evidence requirements.
- **Verification:** HTML tests now; Power BI acceptance checklist later.

## ADR-007 — bounded current warehouse model

- **Status:** Accepted
- **Context:** The synthetic source supports current ticket timestamps, status, site, ticket-level SLA, and core analytical dimensions. It lacks ordered transition history, repeated as-of snapshots, SLA pause calendars, device telemetry, and exposure denominators.
- **Decision:** The warehouse implements bounded current ticket dimensions, derived opened/resolved events, and one current-run snapshot. It must reconcile to curated CSV and must not claim historical-feed behaviour.
- **Alternatives rejected:** decorative enterprise schema; invented transitions/reopens, repeated daily history, SLA pauses, or device telemetry.
- **Consequences:** current-snapshot analytics are verified; history-dependent schema remains separate and blocked.
- **Verification:** ERD, migration tests, key/row/KPI reconciliation.

## ADR-008 — missing-data block

- **Status:** Accepted
- **Context:** The fixed fixture demonstrates current ticket status/backlog, ticket-target SLA, site, and root-cause groupings, but cannot establish representative trends, historical as-of backlog, ordered transitions/reopens, SLA pause/calendar behaviour, exposure-normalised site performance, production telemetry, or predictive validity.
- **Decision:** Only those history- or service-dependent capabilities are `BLOCKED_MISSING_DATA` or `DEFERRED`; implemented current-snapshot pages remain `VERIFIED`.
- **Alternatives rejected:** invented transition history, repeated snapshots, SLA pauses, exposure denominators, telemetry, or production claims.
- **Consequences:** future diagrams/catalogue rows remain visible but cannot be enabled by presentation-only changes.
- **Verification:** mapping statuses, known gaps, repository validator.

## ADR-009 — separated real CI gates

- **Status:** Accepted
- **Context:** Print-only or failure-masked workflows provide no assurance and a monolithic job obscures the failed contract.
- **Decision:** Separate repository integrity, V1 baseline, V2 quality, V1/V2 reconciliation, documentation/mapping, and release workflows. Commands must be executable and non-zero failures block. Upload generated evidence only after producing gates succeed.
- **Alternatives rejected:** echo-only workflows; `continue-on-error`; unconditional release artefacts.
- **Consequences:** branch protection can require meaningful checks and reviewers can diagnose scope.
- **Verification:** workflow syntax, deliberate-failure exercise, first hosted CI run.
