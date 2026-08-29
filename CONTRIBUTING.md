# Contributing

Keep the repository truthful, reproducible, understandable, and proportionate. A change is complete only when implementation, tests, contracts, documentation, diagrams, mappings, and evidence agree.

## Change workflow

1. Open an issue describing the analytical or user problem.
2. Classify the V1 relationship as `retained`, `intended_correction`, `extension`, `retirement`, `blocked`, or `not_applicable`.
3. Create a small branch and avoid unrelated rewrites.
4. Update every affected source, schema, transformation, KPI, dashboard, DQ, parity, documentation, and diagram contract in the same pull request.
5. Run the exact checks documented by V1, V2, or comparison.
6. Link machine evidence; never type a manual `PASS` in place of a report.
7. Complete the pull-request template and obtain required review.

## V1 protection

V1 is the frozen declared baseline. Its analytical meaning, queries, expected results, or manifest cannot change without a human-reviewed re-baselining decision. A security, portability, or documentation correction must preserve results and explain why it is non-semantic.

## V2 and mapping changes

A V2 rule change needs a version, positive and negative tests, affected mapping rows, KPI/DAX/SQL impact, migration note, and rollback approach. An intended difference from V1 needs an approved decision ID in parity configuration and comparison evidence.

## Data changes

Do not commit production or personal data. A fixture change requires provenance, schema validation, checksum, row and column counts, and updated expected results. Never overwrite a fixture in place without recording why.

## Documentation style

Use plain language, exact paths, tested commands, and explicit evidence labels. Detailed diagrams belong in `docs/diagrams/`; the root README remains concise. Do not claim a PBIX, service refresh, warehouse, SLA model, or operating history unless the artefact and current evidence exist.

## Commit quality

Use clear imperative commits such as `Add fail-closed severity reconciliation`. A reviewer must be able to answer: what changed, why, how it fails safely, what proves it, and how to reverse it.
