# Data Dictionary — fact_tickets

## Overview

The `fact_tickets` table captures incident-level data for operational monitoring and analytics.

## Grain

One row per ticket (incident-level granularity)

## Columns

| Column Name        | Data Type | Description        | Business Use           |
| ------------------ | --------- | ------------------ | ---------------------- |
| ticket_id          | BIGINT    | Unique identifier  | Primary key            |
| region             | TEXT      | Geographic region  | Regional analysis      |
| product_area       | TEXT      | System affected    | Root cause analysis    |
| priority           | TEXT      | Incident severity  | SLA tracking           |
| downtime_min       | INT       | Downtime duration  | Impact measurement     |
| error_rate_pct     | FLOAT     | Error rate         | Performance monitoring |
| customers_affected | INT       | Users impacted     | Business impact        |
| incident_severity  | FLOAT     | Derived metric     | Severity scoring       |
| high_impact_flag   | BOOLEAN   | High user impact   | Escalation logic       |
| critical_flag      | BOOLEAN   | High priority flag | Incident response      |
| risk_flag          | BOOLEAN   | Security/data loss | Risk monitoring        |
| priority_score     | INT       | Numeric priority   | Modeling               |

## Notes

* Severity is calculated using downtime and error rate
* Flags are used for fast filtering in dashboards
