CREATE VIEW IF NOT EXISTS vw_ticket_enriched AS
SELECT
    f.ticket_id,
    od.date_iso AS opened_date,
    rd.date_iso AS resolved_date,
    r.region_name AS region,
    s.site_name AS site,
    p.product_area_name AS product_area,
    pr.priority_code AS priority,
    st.status_name AS status,
    c.category_name AS category,
    rc.root_cause_name AS root_cause,
    t.team_name AS owning_team,
    ct.customer_tier_name AS customer_tier,
    f.source_channel,
    f.downtime_minutes,
    f.customers_affected,
    f.error_rate_pct,
    f.response_minutes,
    f.resolution_minutes,
    f.sla_target_minutes,
    f.sla_met_flag,
    f.security_incident_flag,
    f.data_loss_flag,
    f.critical_flag,
    f.risk_flag,
    f.high_impact_flag,
    f.incident_severity,
    f.impact_score,
    f.source_system,
    f.v2_run_id
FROM fact_ticket f
JOIN dim_date od ON od.date_key = f.opened_date_key
LEFT JOIN dim_date rd ON rd.date_key = f.resolved_date_key
JOIN dim_region r ON r.region_key = f.region_key
JOIN dim_site s ON s.site_key = f.site_key
JOIN dim_product_area p ON p.product_area_key = f.product_area_key
JOIN dim_priority pr ON pr.priority_key = f.priority_key
JOIN dim_status st ON st.status_key = f.status_key
JOIN dim_category c ON c.category_key = f.category_key
JOIN dim_root_cause rc ON rc.root_cause_key = f.root_cause_key
JOIN dim_team t ON t.team_key = f.team_key
JOIN dim_customer_tier ct ON ct.customer_tier_key = f.customer_tier_key;

CREATE VIEW IF NOT EXISTS vw_kpi_summary AS
SELECT
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN status_key IN (SELECT status_key FROM dim_status WHERE status_name IN ('Resolved','Closed')) THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN status_key IN (SELECT status_key FROM dim_status WHERE status_name IN ('Open','In Progress')) THEN 1 ELSE 0 END) AS backlog_tickets,
    SUM(critical_flag) AS critical_count,
    SUM(risk_flag) AS risk_count,
    SUM(high_impact_flag) AS high_impact_count,
    SUM(downtime_minutes) AS total_downtime_minutes,
    AVG(downtime_minutes) AS average_downtime_minutes,
    SUM(customers_affected) AS customers_affected,
    SUM(customers_affected * downtime_minutes) AS customer_minutes_impacted,
    AVG(incident_severity) AS average_incident_severity,
    AVG(resolution_minutes) / 60.0 AS average_resolution_hours,
    SUM(CASE WHEN sla_met_flag = 1 THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN sla_met_flag IS NOT NULL THEN 1 ELSE 0 END) AS sla_eligible_count
FROM fact_ticket;

CREATE VIEW IF NOT EXISTS vw_priority_summary AS
SELECT p.priority_code AS priority, COUNT(*) AS ticket_count,
       SUM(f.critical_flag) AS critical_count, AVG(f.incident_severity) AS average_severity
FROM fact_ticket f JOIN dim_priority p ON p.priority_key=f.priority_key
GROUP BY p.priority_code;

CREATE VIEW IF NOT EXISTS vw_region_summary AS
SELECT r.region_name AS region, COUNT(*) AS ticket_count,
       SUM(f.downtime_minutes) AS downtime_minutes, SUM(f.customers_affected) AS customers_affected
FROM fact_ticket f JOIN dim_region r ON r.region_key=f.region_key
GROUP BY r.region_name;

CREATE VIEW IF NOT EXISTS vw_product_summary AS
SELECT p.product_area_name AS product_area, COUNT(*) AS ticket_count,
       SUM(f.downtime_minutes) AS downtime_minutes, AVG(f.incident_severity) AS average_severity
FROM fact_ticket f JOIN dim_product_area p ON p.product_area_key=f.product_area_key
GROUP BY p.product_area_name;

CREATE VIEW IF NOT EXISTS vw_sla_summary AS
SELECT p.priority_code AS priority,
       SUM(CASE WHEN f.sla_met_flag = 1 THEN 1 ELSE 0 END) AS sla_met_count,
       SUM(CASE WHEN f.sla_met_flag IS NOT NULL THEN 1 ELSE 0 END) AS eligible_count,
       CASE WHEN SUM(CASE WHEN f.sla_met_flag IS NOT NULL THEN 1 ELSE 0 END)=0 THEN NULL
            ELSE 1.0 * SUM(CASE WHEN f.sla_met_flag = 1 THEN 1 ELSE 0 END)
                 / SUM(CASE WHEN f.sla_met_flag IS NOT NULL THEN 1 ELSE 0 END) END AS compliance_rate
FROM fact_ticket f JOIN dim_priority p ON p.priority_key=f.priority_key
GROUP BY p.priority_code;

CREATE VIEW IF NOT EXISTS vw_daily_backlog AS
SELECT d.date_iso,
       SUM(CASE WHEN f.opened_date_key <= d.date_key AND (f.resolved_date_key IS NULL OR f.resolved_date_key > d.date_key) THEN 1 ELSE 0 END) AS backlog_count
FROM dim_date d CROSS JOIN fact_ticket f
GROUP BY d.date_key, d.date_iso
ORDER BY d.date_key;

