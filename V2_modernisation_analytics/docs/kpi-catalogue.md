# KPI catalogue

All measures use accepted curated tickets at one-row-per-ticket grain unless stated otherwise. Rates are stored as 0–1 decimals and displayed as percentages. Counts are exact integers. Durations are minutes unless the name says hours.

| KPI | Definition / exclusions | Reconciliation |
|---|---|---|
| Total tickets | count of accepted unique tickets | V1, curated and warehouse exact |
| Opened tickets | accepted record count in current snapshot | curated exact |
| Resolved tickets | status in Resolved/Closed | warehouse view/dashboard |
| Backlog tickets | status not Resolved/Closed | warehouse view/dashboard |
| Critical count/rate | `critical_flag`; count / total | DER-001 and dashboard |
| Risk count/rate | `risk_flag`; count / total | DER-001 and dashboard |
| High-impact count/rate | `high_impact_flag`; count / total | DER-001 and dashboard |
| Total downtime | sum `downtime_minutes` | curated/warehouse |
| Average downtime | arithmetic mean downtime across all tickets | four decimals |
| Customers affected | sum `customers_affected` | curated/warehouse |
| Customer-minutes impacted | sum customers × downtime per ticket | explicit heuristic exposure metric |
| Average incident severity | mean versioned 0–100 severity | four decimals; not a probability |
| Average resolution hours | mean only where resolution present | excludes backlog |
| P50/P90 resolution hours | linear-interpolated percentile on resolved population | resolved only |
| SLA eligible | count terminal rows with derived SLA flag | unresolved excluded |
| SLA met | eligible rows where resolution ≤ target | unresolved excluded |
| SLA compliance rate | met / eligible; zero only if no eligible rows in machine metric | denominator displayed |
| Tickets by priority | exact count by P1–P4 | V1 parity |
| Tickets by region | exact count by governed region | V1 parity |
| Tickets by product area | exact count by product | V1 parity |
| Tickets by region/priority | exact two-dimensional count | V1 parity |
| Tickets by status/site/root cause/team/month | exact grouped counts | V2 extension |

Power BI DAX and SQL references must preserve the same grain, denominator, exclusions and rounding. A visual title alone is not a KPI definition. See `bi/measures.csv`, `bi/dax/measures.dax` and `sql/reconciliation/`.
