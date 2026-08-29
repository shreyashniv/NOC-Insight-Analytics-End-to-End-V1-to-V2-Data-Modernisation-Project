# Acceptance criteria and definition of done

All required items below must be true for the corresponding release claim.

## Repository integrity

- Exact authoritative V1 and V2 directories exist; no archive, legacy, or unversioned active copy competes.
- Root contains shared navigation/governance/comparison/CI material rather than a third implementation.
- No empty placeholders, `.DS_Store`, caches, virtual environments, local databases, personal absolute paths, credentials, or generated audit packages are tracked.
- Line endings, text/binary rules, ignore rules, filenames, internal links, JSON/YAML/CSV syntax, and Python compilation pass.
- Authorship, licence, provenance, evidence labels, security policy, and limitations are present and consistent.

## V1

- The declared-baseline identity and non-production caveat are explicit.
- Six-field schema, SQL queries, environment, fixture checksum, and expected results are versioned.
- A clean-start run produces manifest, exports, checksums, and passing regression tests.
- Deliberate schema, duplicate-key, expected-result, and checksum failures make V1 fail.
- Any semantic change has a re-baselining decision and old/new evidence.

## V2

- Installation and CLI help work in a clean supported environment.
- Configuration is portable and contains no secret or personal path.
- Extract validates source identity; transformation rules are versioned; DQ fails closed; publication is transactional.
- The curated result uses the exact governed 36-column output contract, in `CURATED_FIELDS` order, with one unique row per `ticket_id`; configured output fields and the emitted header match exactly.
- The severity score (including its governed P1-P4 priority contribution), impact score, high-impact, critical, risk, and ticket-level SLA results independently recalculate exactly.
- Run manifest, JSONL logs, DQ report, curated checksum, and output inventory share one `v2_run_id`.
- Unit, contract, integration, negative, and deterministic-repeat tests pass.
- A failed run cannot leave a success manifest or overwrite last-known-good output.

## Mapping and comparison

- Every material V1 component, field, transformation, KPI, and dashboard question has exactly one mapping relationship.
- Every V2-only output has a definition, rule version, owner, tests, evidence route, and V1 relationship.
- Both versions use the same verified source hash and population.
- Shared row identity, six fields, total count, priority, region, product, and region-priority outputs pass parity.
- Missing/extra IDs and mismatches are reported at safe row level.
- The comparator reads exported results independently and does not call V2 business rules.
- Missing proof or unapproved difference makes overall comparison fail.
- A passing package contains manifest, summary, details, checksums, and all three run/comparison IDs.

## Dashboards and Power BI

- Generated HTML dashboard is current, portable, uses only supported fields, and reconciles to its curated run.
- `V2_modernisation_analytics/bi/` contains valid theme, parameters, M, DAX, page, visual, measure, refresh, and test specifications.
- The repository makes no PBIX claim while a PBIX is absent.
- Before a Power BI release: build the report, parameterise the source, perform clean-machine refresh, reconcile exported DAX, run accessibility/performance tests, and update exact inventories/screenshots.
- Every current page states units, denominator, filter behaviour, refresh/run identity, and limitations.
- Only capabilities requiring unavailable history or services—ordered transition/reopen sequences, retained daily backlog/ageing, SLA pause calendars/effective-dated policy, exposure-normalised site rates, device telemetry, forecasting/prediction, and production real-time monitoring—remain `BLOCKED_MISSING_DATA` or `DEFERRED`. Current-snapshot backlog, ticket-level SLA, site, and root-cause views are `VERIFIED`.

## CI and security

- Pull requests invoke real integrity, V1, V2, comparison, syntax, and mapping checks.
- No required check uses failure masking, `continue-on-error`, or a command that only prints success.
- Deliberately broken source, rule, expected result, mapping, parity, syntax, and secret cases fail the intended gate.
- Artifacts upload only after successful producing gates and have explicit retention.
- Branch protection requires review for workflows, data contracts, DQ, formulas, SQL, mappings, and security.

## Documentation and operations

- Root, V1, and V2 READMEs describe the same tested commands and status.
- Architecture, lineage, ERDs, DQ, CI, dashboard, and lifecycle Mermaid sources match the implementation and blocked boundary.
- Runbooks cover clean start, failure diagnosis, data-quality response, credential incident, rollback, and Power BI refresh.
- Decisions, risks, issues, contract changes, releases, evidence index, changelog, and roadmap are current.
- Example logs remain under `examples/sample_logs_only/`, include `SAMPLE_NON_RUNTIME`, and are never cited as operating history.

## Release sign-off

Release identity, commit, supported runtime, source checksum, version manifests, test results, DQ/reconciliation summaries, current limitations, licence/provenance, and release checksums are complete. A new reviewer can reproduce V1, run V2, compare both, and explain unsupported claims without author assistance.
