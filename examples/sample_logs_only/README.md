# Sample evidence formats — NOT RUNTIME EVIDENCE

`sample=true`

Everything in this directory is a deliberately invented format example. It demonstrates safe field names, status language, correlation IDs, rule detail, and redaction behaviour. It was **not** emitted by an execution and does not show that any pipeline, comparison, dashboard refresh, alert, person, or date actually operated.

Rules:

- Keep `sample=true` in every JSON/JSONL record.
- Keep sample identities prefixed `sample-`.
- Never copy these files into `artifacts/`, a release evidence package, or a dashboard as proof.
- Never replace machine evidence with an edited example.
- Use no secrets, credentials, personal paths, real customer identifiers, or production data.
- Runtime log schemas may be inspired by these files, but a runtime logger adds actual run identity and machine timestamps itself.

The current examples cover V1 execution, V2 pipeline/DQ, independent comparison, and a demonstration manifest. They are intentionally short and non-operational.
