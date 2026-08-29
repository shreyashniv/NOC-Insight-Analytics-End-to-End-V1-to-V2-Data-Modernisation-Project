# Roadmap

Work is ordered by trust and dependency. A later phase is not complete while an earlier required gate is red.

## Phase 0 — safety and ownership

Confirm rights, attribution, licence, secret-free content, and one authoritative V1/V2 boundary. Acceptance: provenance, authorship, integrity, and tree checks pass.

## Phase 1 — freeze and reproduce V1

Capture the declared six-field baseline, environment, manifest, queries, expected results, and regression checks. Acceptance: a clean run reproduces checksummed exports without changing analytical meaning.

## Phase 2 — canonical input and mappings

Govern one source fixture and complete component, schema, transformation, KPI, and dashboard mappings. Acceptance: every material V1 element has one relationship and every intended difference has a decision.

## Phase 3 — executable V2

Implement configuration, extract, transform, fail-closed validation, curated outputs, manifests, structured logs, deterministic tests, and a generated HTML dashboard. Acceptance: clean-start execution succeeds and deliberate failures fail safely.

## Phase 4 — bounded warehouse reference

Support the current ticket-grain star model and independent SQL KPIs. Acceptance: rows, keys, derived fields, and KPIs reconcile with curated output.

## Phase 5 — independent alignment

Run both versions on the same source and publish checksummed comparison evidence. Acceptance: parity and approved differences pass; missing proof blocks publication.

## Phase 6 — real Power BI report

Build a PBIX from `V2_modernisation_analytics/bi/`, use portable parameters, refresh it from current V2 evidence, and test accessibility and performance. Acceptance: SQL/DAX/comparison values reconcile and a clean-machine refresh succeeds. Power BI Service evidence is required only when the service is genuinely configured.

## Phase 7 — CI, security, and operations

Protect branches, require real gates, publish current artefacts, and exercise runbooks. Acceptance: deliberately broken V1, V2, mapping, comparison, documentation, and secret cases each fail the relevant gate.

## Phase 8 — release

Finalise current evidence, version notes, checksums, limitations, and reproduction instructions. Acceptance: a new reviewer can reproduce V1, run V2, compare both, and identify unsupported capabilities.

## Verified synthetic extensions and blocked expansion

The deterministic 32-row fixture now governs ticket timestamps, current status, site, category/root cause, response/resolution duration, and per-ticket SLA target. Current-snapshot volume/backlog, resolution, site, root-cause, and SLA measures are V2 extensions and may be called `VERIFIED` only when their executable tests and run evidence pass.

Production ingestion, streaming or real-time operation, change/event transition history, reopen sequences, daily backlog snapshots, SLA pause calendars, device/network telemetry, external alert delivery, forecasting, anomaly detection, predictive breach risk, and Power BI Service deployment remain `DEFERRED` or `BLOCKED_MISSING_DATA`. Each requires a governed source, representative history, DQ, tests, monitoring, and an approved decision.
