# Decision log

This register is the index. Detailed rationale is in `adrs/README.md`. Status values are `PROPOSED`, `ACCEPTED`, `SUPERSEDED`, and `REJECTED`.

| ID | Date | Status | Decision | Owner | Evidence/record | Review trigger |
|---|---|---|---|---|---|---|
| ADR-001 | 2026-08-18 | ACCEPTED | Preserve exact authoritative V1/V2 boundaries and central root governance | Repository owner | `adrs/README.md`; integrity check | Repository restructure |
| ADR-002 | 2026-08-18 | ACCEPTED | Use one checksummed canonical synthetic fixture for both versions | Data owner | provenance; source schema/checksum | Fixture or licence change |
| ADR-003 | 2026-08-18 | ACCEPTED | Compare exported evidence independently | Comparison owner | parity policy; negative tests | Comparison engine change |
| ADR-004 | 2026-08-18 | ACCEPTED | Version reviewed V2 severity/impact/critical/risk rules | Analytics owner | transformation and KPI mappings | Rule or threshold change |
| ADR-005 | 2026-08-18 | ACCEPTED | Fail closed and publish success only after all blocker gates | DQ owner | DQ config/tests/manifests | Publication semantics change |
| ADR-006 | 2026-08-18 | ACCEPTED | Provide HTML reporting plus Power BI build specification without fake PBIX | BI owner | `V2_modernisation_analytics/bi/`; dashboard tests | Real PBIX added |
| ADR-007 | 2026-08-18 | ACCEPTED | Keep warehouse model bounded to supported ticket grain | Data engineer | current ERD and SQL tests | New source contract |
| ADR-008 | 2026-08-18 | ACCEPTED | Block lifecycle/SLA/time/site features until genuine data exists | Data owner | known gaps and future ERD | Governed fields become available |
| ADR-009 | 2026-08-18 | ACCEPTED | Separate integrity, V1, V2, comparison, and release CI gates | Repository owner | `.github/workflows/` | CI platform or branch policy change |

## Decision procedure

1. Describe the problem and why the status quo is insufficient.
2. List feasible alternatives, including doing nothing.
3. State effects on V1 meaning, V2 contracts, data, DQ, KPIs, dashboards, security, cost, and rollback.
4. Link tests and machine evidence.
5. Obtain the responsible owner approval before merging.
6. Update this register and affected mappings in the same pull request.

An intended parity difference cannot rely on a `PROPOSED` decision.
