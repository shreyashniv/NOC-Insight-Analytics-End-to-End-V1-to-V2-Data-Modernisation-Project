# Risk and issue register

Scale: likelihood and impact are `Low`, `Medium`, or `High`. Residual risk is reviewed at each release. Dates are targets, not proof of completion.

| ID | Type | Risk or issue | Likelihood | Impact | Control/action | Owner | Target | Status | Evidence | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| RSK-001 | Risk | Synthetic data may be mistaken for real NOC performance | Medium | High | Prominent provenance and limitation labels | Repository owner | Each release | CONTROLLED | `DATA_PROVENANCE.md` | Medium |
| RSK-002 | Risk | V1 may be described as historical production | Medium | High | Declared/reconstructed language in README manifests and comparison | V1 owner | Each release | CONTROLLED | `AUTHENTICITY.md` | Low |
| RSK-003 | Risk | Personal path breaks clean-machine execution | Medium | Medium | Relative configuration and CI clean-start test | V2 owner | Continuous | MITIGATED | V2 integration test | Low |
| RSK-004 | Risk | Secret or private data reaches Git/logs | Low | High | Ignore rules scanning redaction and incident runbook | Security owner | Continuous | OPEN | workflow evidence | Medium |
| RSK-005 | Risk | Comparator reuses V2 logic and self-confirms a defect | Low | High | Output-only independent implementation and mutation tests | Comparison owner | Continuous | MITIGATED | comparison tests | Low |
| RSK-006 | Risk | Fixed severity/high-impact thresholds are mistaken for production calibration | Medium | High | Version rules and require sensitivity/owner calibration before real use | Analytics owner | Before real use | CONTROLLED | transformation mapping and DQ report | Medium |
| RSK-007 | Risk | Composite severity is interpreted as an objective scale | Medium | Medium | Units/rationale caveat and sensitivity review | Analytics owner | Before real use | OPEN | KPI catalogue | Medium |
| RSK-008 | Risk | Partial files survive a failed run | Low | High | Staging transactional publish and failed manifest | V2 owner | Continuous | MITIGATED | deliberate failure tests | Low |
| RSK-009 | Risk | Green CI masks skipped or failed checks | Low | High | No failure masking real commands required checks | Repository owner | Continuous | MITIGATED | workflow definitions and runs | Low |
| RSK-010 | Risk | Power BI specification is mistaken for completed report | Medium | High | `STATIC_BUILD_SPECIFICATION` labels and explicit absent-PBIX status | BI owner | Until built | OPEN | `V2_modernisation_analytics/bi/STATUS.md` | Medium |
| RSK-011 | Risk | DAX disagrees with Python/SQL | Medium | High | Export and independently reconcile governed measures | BI owner | Before PBIX release | OPEN | BI reconciliation evidence | Low after control |
| RSK-012 | Risk | Current-snapshot lifecycle/SLA visuals are mistaken for historical or enterprise-policy evidence | Medium | High | Label current-ticket scope and block transition, daily-ageing, and pause-calendar claims | Data owner | Each release | CONTROLLED | known gaps and ADR-008 | Low |
| RSK-013 | Risk | Dependency vulnerability goes unnoticed | Medium | Medium | Resolved dependencies automated review and scanning | Security owner | Continuous | OPEN | dependency workflow result | Medium |
| RSK-014 | Risk | Example logs become fake operating history | Medium | High | Isolated directory embedded labels and validator prohibition | Operations owner | Continuous | MITIGATED | repository integrity test | Low |
| RSK-015 | Risk | CSV formula injection affects reviewers | Low | High | Treat source as data; escape dangerous export cells; no automatic spreadsheet execution | Data owner | Continuous | OPEN | contract/security tests | Medium |
| RSK-016 | Risk | Public fixture rights are unclear | Low | High | Licence/provenance review before redistribution | Repository owner | Before release | OPEN | provenance decision | Medium |
| ISS-001 | Issue | Real PBIX is not included | Certain | Medium | Build from portable pack and complete refresh/test evidence | BI owner | Future release | OPEN | Power BI acceptance checklist | Not applicable |
| ISS-002 | Issue | Representative event/snapshot history, SLA pause calendars, exposure denominators, and production sources are absent | Certain | High | Keep only history/service-dependent expansions blocked and source governed evidence before enabling them | Data owner | Unscheduled | BLOCKED_MISSING_DATA | ADR-008 | Not applicable |

## Escalation

Any high-impact open risk blocks a release if its release condition can occur. A blocker DQ or security incident blocks publication immediately. Closure requires evidence; changing `Status` alone is not closure.
