# Documentation map

The root README is the short front door. This directory owns cross-version design, governance, operating guidance, mappings, diagrams, and evidence navigation.

## Routes

- **Understand V1 and V2:** `v1-v2/README.md`
- **See architecture and flows:** `diagrams/README.md`
- **Run or recover the system:** `runbooks/`
- **Review decisions and risk:** `governance/`
- **Find proof:** `evidence-index.md`

Version-specific implementation detail belongs inside the corresponding V1 or V2 directory. Cross-version policy belongs here. Generated evidence belongs under `artifacts/`, not in documentation. Example-only material belongs under `examples/sample_logs_only/`.

Every document uses the evidence vocabulary in `../AUTHENTICITY.md`. A diagram or build specification is not runtime proof. Current ticket timestamps, status, site, backlog, root cause, and ticket-target SLA are governed synthetic extensions; ordered transition history, repeated snapshots, SLA pause calendars, exposure denominators, device telemetry, and production history remain `BLOCKED_MISSING_DATA` or `DEFERRED`.
