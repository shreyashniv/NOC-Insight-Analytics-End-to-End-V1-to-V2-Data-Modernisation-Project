# Metric and classification rationale

## Severity correction

The audited notebook combined unlike raw units directly and later overwrote some classification logic. V2 records that issue as an intended correction and uses a bounded model:

- priority contributes P1 40, P2 25, P3 15 or P4 5 points;
- downtime contributes up to 20 points after normalising against 480 minutes;
- affected customers contribute up to 15 points after normalising against 10,000;
- error rate contributes up to 10 points after normalising against 10%;
- security adds 10 and data loss adds 5 points; and
- the final value is capped at 100 and rounded to four decimals.

This score is a transparent prioritisation heuristic, not a statistical probability, contractual SLA or prediction. The thresholds are training assumptions and require owner calibration on real governed data.

## Flags

`critical_flag` protects obvious P1/security/data-loss cases. `risk_flag` broadens review to error rate ≥5% or customers ≥5,000. `high_impact_flag` identifies severity ≥65, downtime ≥240 minutes or customers ≥10,000. They answer different questions and may overlap; totals must not be added together as mutually exclusive categories.

## Customer-minutes

Customer-minutes impacted multiplies a point-in-time affected-customer estimate by downtime. It is useful for ranking synthetic scenarios but can overstate or understate true exposure if customer count changes during an incident. A production implementation needs time-varying impact observations.

## SLA

The fixture attaches one target to each ticket. Compliance is evaluated only after terminal resolution. It does not model pause clocks, business calendars, entitlement changes or effective-dated policies. Those require a policy dimension and event history before production use.
