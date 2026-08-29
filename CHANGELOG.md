# Changelog

All notable changes are recorded here. Semantic versioning begins after the reconstructed release passes its gates.

## [Unreleased]

### Added

- Authoritative V1 and V2 boundaries, a checksummed shared fixture, reproducible execution, fail-closed DQ, independent comparison, governance, dense diagrams, a portable Power BI build pack, and real CI gates.

### Clarified

- V1 is a declared/reconstructed baseline, not proven historical production.
- Example logs are `SAMPLE_NON_RUNTIME`.
- No PBIX is fabricated; the build pack is `STATIC_BUILD_SPECIFICATION` until assembled and tested.
- The audited 50,000-row dataset is historical audit context only and is not redistributed; the executable package uses a new deterministic 32-row synthetic ticket fixture under decision `ADR-002` (`DATA-BASIS-SUBSTITUTION`).
- Ticket timestamps, current status, site, root cause, current-snapshot backlog, and ticket-level SLA are governed `V2_EXTENSION` capabilities for the synthetic fixture. Event-transition history, daily snapshots, production/real-time ingestion, device/network telemetry, external alerts, prediction, and Power BI Service remain deferred or blocked.
- The V2 2.0 severity/risk/critical/high-impact rules are intended corrections/extensions and are never mislabelled as parity with the audited notebook formula.

## [0.0.0-reviewed-source] - 2026-08-18

- Records the audited source boundary at commit `1b5643fa72e34bde75faa17321728bc232551824`.
- This is an origin marker, not a reconstructed software release or proof that former placeholders were operational.
