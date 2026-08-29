# Data provenance and permitted use

## Scope

The repository demonstrates NOC ticket analytics using synthetic or redistributable example data. It must not contain customer, employee, security, credential, or production incident data.

## Canonical comparison input

The authoritative redistributable fixture is `shared/data/sample/canonical_ticket_snapshot.csv`: a newly generated, deterministic, explicitly synthetic 32-row ticket snapshot with a governed 23-field source contract. Its companion `SHA256SUMS` and JSON Schema establish identity and structure. V1 and V2 consume the same verified snapshot during comparison; neither version may keep an untracked, privately modified copy.

## Original reviewed dataset

The reviewed source repository contained a 50,000-row synthetic ticket dataset with 33 source columns and a 50,000-row, 15-column curated output. Its creator/licence/redistribution basis was not sufficiently established for this reconstructed package. Those figures are **historical audit facts only** and are absent from current runtime evidence.

Decision `ADR-002` therefore makes a deliberate **DATA-BASIS-SUBSTITUTION**: this package uses the new 32-row synthetic fixture rather than copying the audited dataset. The fixture includes governed timestamps, current status, site, category/root cause, response/resolution durations, and a per-ticket SLA target so these can be tested as synthetic V2 extension capabilities. Results must always be described as demonstration results, never as observed NOC performance.

## Data classifications

| Classification | Repository handling |
|---|---|
| Public synthetic fixture | May be tracked when small, documented, checksummed, and licence-compatible |
| Generated local raw/staged/curated data | Normally ignored; publish only a small approved release fixture |
| Credentials and connection strings | Never committed |
| Personal or production operational data | Never committed without a documented legal, privacy, security, and minimisation review |
| Machine-generated evidence | Stored under `artifacts/`, normally ignored, with selective checksummed release packaging |
| Example logs | Stored only under `examples/sample_logs_only/` and labelled `SAMPLE_NON_RUNTIME` |

## Lineage controls

1. Verify the input contract and SHA-256 before computation.
2. Record input identity in each run manifest.
3. Keep transformations versioned and testable.
4. Preserve quarantined failures locally; never silently drop invalid rows.
5. Publish output counts, rule results, and checksums.
6. Reconcile V1 and V2 independently from exported results.
7. Never edit a committed expected result without a documented re-baselining decision.

## Supported and unsupported data capabilities

The current synthetic contract supports ticket open/resolution timestamps, current status, site, category/root cause, response/resolution duration, SLA target, risk inputs, and current-snapshot backlog/SLA calculations. These are `V2_EXTENSION` capabilities and become `VERIFIED` only after executable evidence passes.

The fixture is not an event stream or daily snapshot history. It does not support transition-path analysis, reopen sequences, SLA pause calendars, device/network telemetry, real production freshness, streaming/real-time claims, service alert delivery, causal conclusions, or predictive modelling. Those remain `DEFERRED` or `BLOCKED_MISSING_DATA` until a separate governed source and evidence chain exists.
