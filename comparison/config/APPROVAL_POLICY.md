# Approved-difference policy

An intended V1-to-V2 change is not a silent exception. Before a comparison run,
add a version-controlled entry to `approved_differences.json` with:

- a unique `approval_id`;
- one `scope`: `source`, `schema`, `row`, `kpi`, `mapping`, `correction`,
  `classification`, `dashboard`, or `component`;
- the exact comparator `rule_id`;
- the exact result key (wildcards are rejected);
- `status` equal to `APPROVED`;
- a specific rationale and quantified expected impact;
- an accountable role, approval UTC timestamp, and expiry date.

Example shape (illustrative only, not an active approval):

```json
{
  "approval_id": "ADR-EXAMPLE-001",
  "scope": "kpi",
  "rule_id": "PAR-006",
  "key": "TOTAL_TICKETS||",
  "status": "APPROVED",
  "rationale": "Explain the intended correction and its measured effect.",
  "expected_impact": "V2 exceeds V1 by exactly one quarantined duplicate removal.",
  "approver_role": "Analytics Owner",
  "approved_at_utc": "2026-08-18T00:00:00Z",
  "expires_on": "2026-09-18"
}
```

Expired entries fail governance. Unused active entries are reported as warnings
so the register can be cleaned. Approval changes alter `comparison_id`.
