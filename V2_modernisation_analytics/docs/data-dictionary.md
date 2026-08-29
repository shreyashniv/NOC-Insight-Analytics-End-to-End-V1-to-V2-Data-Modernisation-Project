# Curated ticket data dictionary

Grain: one row per unique `ticket_id`. Contract version: `noc-ticket-curated-v2` 2.0.0. All timestamps are UTC ISO-8601 strings. Blank conditional values are represented as empty CSV fields, not fabricated zeros.

| Field | Type / null | Meaning and control |
|---|---|---|
| `ticket_id` | string, required, unique | synthetic business key |
| `opened_at_utc` | UTC timestamp, required | ticket opening time |
| `resolved_at_utc` | UTC timestamp, conditional | required for Resolved/Closed; blank otherwise |
| `opened_date` | date, derived | UTC calendar date from opening timestamp |
| `opened_month` | `YYYY-MM`, derived | reporting month from opening timestamp |
| `day_of_week` | string, derived | English weekday from opening timestamp |
| `region` | enum, required | East, North, South or West |
| `site` | string, required | synthetic operating-site code |
| `product_area` | string, required | Core Network, Mobile, Broadband or Cloud in fixture |
| `priority` | enum, required | P1 highest through P4 lowest |
| `status` | enum, required | Open, In Progress, Resolved or Closed |
| `category` | string, required | current ticket category |
| `root_cause` | string, conditional | known for terminal tickets; blank/Unknown for unresolved examples |
| `owning_team` | string, required | accountable synthetic operations team |
| `source_channel` | string, required | synthetic intake channel |
| `customer_tier` | string, required | synthetic Standard, Business or Enterprise tier |
| `downtime_minutes` | decimal, required, 0–10,080 | service-impact duration; not resolution time |
| `customers_affected` | integer, required, 0–1,000,000 | impacted-customer count in synthetic scenario |
| `error_rate_pct` | decimal, required, 0–100 | observed error percentage |
| `response_minutes` | integer, required, non-negative | opening-to-first-response duration |
| `resolution_minutes` | integer, conditional | opening-to-resolution duration; blank while unresolved |
| `resolution_hours` | decimal, conditional, derived | `resolution_minutes / 60`, four decimals |
| `sla_target_minutes` | integer, required, positive | governed target attached to synthetic ticket |
| `sla_met_flag` | Boolean, conditional, derived | resolution duration ≤ target; blank if unresolved |
| `customer_sentiment` | enum, required | Negative, Neutral, Positive or Unknown |
| `security_incident_flag` | Boolean, required | synthetic security indicator |
| `data_loss_flag` | Boolean, required | synthetic data-loss indicator |
| `critical_flag` | Boolean, derived | P1 or security or data loss |
| `risk_flag` | Boolean, derived | security, data loss, error ≥5%, or customers ≥5,000 |
| `high_impact_flag` | Boolean, derived | severity ≥65, downtime ≥240, or customers ≥10,000 |
| `incident_severity` | decimal 0–100, derived | versioned normalised severity formula |
| `impact_score` | integer 0–100, derived | rounded severity score |
| `source_system` | string, required | constant `synthetic_noc_lab` in fixture |
| `transformation_version` | string, derived | business-rule implementation version |
| `v2_run_id` | string, derived | immutable run identity |
| `source_row_number` | integer ≥2, derived | source CSV line for safe traceability |

## Sensitivity

All committed values are synthetic public training data. Field names such as customer tier describe an analytical concept but contain no real customer identity. A production contract must separately classify identifiers, free text, network addresses, location and security data; the synthetic label must never be inherited automatically.
