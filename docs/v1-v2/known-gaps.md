# Known gaps and honest limitations

## Current design limitations

| Gap | Status | Why it matters | Required next evidence |
|---|---|---|---|
| Source is synthetic | Known limitation | Results demonstrate method rather than real NOC performance | Governed real dataset and use approval before real-world conclusions |
| Data is a fixed synthetic cohort | Known limitation | Current-snapshot metrics are reproducible but cannot prove representative trend, freshness, or operational service level | Genuine timestamped extracts with retention, coverage, and freshness policy |
| Severity/high-impact thresholds are training assumptions | Known limitation | Fixed rules are reproducible but are not stakeholder-calibrated for production | Retain versioned rules and complete sensitivity analysis plus owner calibration before operational use |
| Severity combines different units | Known limitation | Score is a prioritisation heuristic not a physical measurement | Stakeholder validation and sensitivity analysis before operational use |
| V1 is reconstructed/declared | Known limitation | It is not proof of historical production | Separate historical evidence if such a claim is ever required |
| No real PBIX in this package | `STATIC_BUILD_SPECIFICATION` | Portable design does not prove refresh or visual behaviour | Built PBIX plus clean refresh accessibility performance and KPI evidence |
| No Power BI Service | `NOT_APPLICABLE` | No scheduled refresh or workspace evidence | Genuine tenant deployment decision and retained service evidence |
| Current warehouse support is bounded | Implemented boundary | Only ticket-grain current dimensions are defensible | Independent SQL tests and explicit model version |

## Blocked by missing data

| Capability | Delivery status | Missing requirements |
|---|---|---|
| Representative multi-period ticket trend | `BLOCKED_MISSING_DATA` | Retained extracts with representative coverage and genuine freshness evidence |
| Historical backlog ageing/as-of trend | `BLOCKED_MISSING_DATA` | Current backlog is implemented; repeated as-of snapshots and ageing history are absent |
| Enterprise SLA pause/calendar/effective-dated policy | `BLOCKED_MISSING_DATA` | Current ticket-target compliance is implemented; pause calendars, policy versions, and eligibility history are absent |
| Lifecycle transitions and reopen rate | `BLOCKED_MISSING_DATA` | Ordered event/status history with event identity |
| Exposure-normalised site performance | `BLOCKED_MISSING_DATA` | Current ticket-count grouping is implemented; a site master and exposure denominator are absent |
| Historical root-cause Pareto/taxonomy quality | `BLOCKED_MISSING_DATA` | Current root-cause grouping is implemented; representative history and taxonomy-quality evidence are absent |
| Forecasting and anomaly detection | `BLOCKED_MISSING_DATA` | Sufficient representative time series and evaluation protocol |
| Predictive SLA breach risk | `BLOCKED_MISSING_DATA` | Valid labels, leakage controls, fairness review, calibration, monitoring |

## Operational boundaries

- The repository is a portfolio-scale batch demonstration, not a 24x7 managed service.
- Local artifact retention is not an enterprise audit archive.
- GitHub Actions evidence exists only after workflows run in the target repository.
- Dependency scanning output is current only for the run and date that produced it.
- Example logs show schema and tone only; they are not historical telemetry.
- A successful fixed fixture run does not prove performance at production volume.

## Review rule

Each gap is reviewed at release. Closing a gap requires implementation and current machine evidence; deleting this statement or changing its label is not closure.
