PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    date_iso TEXT NOT NULL UNIQUE,
    year_number INTEGER NOT NULL,
    month_number INTEGER NOT NULL CHECK (month_number BETWEEN 1 AND 12),
    month_name TEXT NOT NULL,
    day_number INTEGER NOT NULL CHECK (day_number BETWEEN 1 AND 31),
    day_of_week TEXT NOT NULL,
    day_of_week_number INTEGER NOT NULL CHECK (day_of_week_number BETWEEN 1 AND 7)
);

CREATE TABLE IF NOT EXISTS dim_region (
    region_key INTEGER PRIMARY KEY AUTOINCREMENT,
    region_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_site (
    site_key INTEGER PRIMARY KEY AUTOINCREMENT,
    site_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_product_area (
    product_area_key INTEGER PRIMARY KEY AUTOINCREMENT,
    product_area_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_priority (
    priority_key INTEGER PRIMARY KEY AUTOINCREMENT,
    priority_code TEXT NOT NULL UNIQUE CHECK (priority_code IN ('Unknown','P1','P2','P3','P4'))
);
CREATE TABLE IF NOT EXISTS dim_status (
    status_key INTEGER PRIMARY KEY AUTOINCREMENT,
    status_name TEXT NOT NULL UNIQUE CHECK (status_name IN ('Unknown','Open','In Progress','Resolved','Closed'))
);
CREATE TABLE IF NOT EXISTS dim_category (
    category_key INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_root_cause (
    root_cause_key INTEGER PRIMARY KEY AUTOINCREMENT,
    root_cause_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_team (
    team_key INTEGER PRIMARY KEY AUTOINCREMENT,
    team_name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_customer_tier (
    customer_tier_key INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_tier_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS fact_ticket (
    ticket_key INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL UNIQUE,
    opened_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    resolved_date_key INTEGER REFERENCES dim_date(date_key),
    region_key INTEGER NOT NULL REFERENCES dim_region(region_key),
    site_key INTEGER NOT NULL REFERENCES dim_site(site_key),
    product_area_key INTEGER NOT NULL REFERENCES dim_product_area(product_area_key),
    priority_key INTEGER NOT NULL REFERENCES dim_priority(priority_key),
    status_key INTEGER NOT NULL REFERENCES dim_status(status_key),
    category_key INTEGER NOT NULL REFERENCES dim_category(category_key),
    root_cause_key INTEGER NOT NULL REFERENCES dim_root_cause(root_cause_key),
    team_key INTEGER NOT NULL REFERENCES dim_team(team_key),
    customer_tier_key INTEGER NOT NULL REFERENCES dim_customer_tier(customer_tier_key),
    source_channel TEXT NOT NULL,
    downtime_minutes REAL NOT NULL CHECK (downtime_minutes >= 0),
    customers_affected INTEGER NOT NULL CHECK (customers_affected >= 0),
    error_rate_pct REAL NOT NULL CHECK (error_rate_pct BETWEEN 0 AND 100),
    response_minutes INTEGER NOT NULL CHECK (response_minutes >= 0),
    resolution_minutes INTEGER CHECK (resolution_minutes >= 0 OR resolution_minutes IS NULL),
    sla_target_minutes INTEGER NOT NULL CHECK (sla_target_minutes > 0),
    sla_met_flag INTEGER CHECK (sla_met_flag IN (0,1) OR sla_met_flag IS NULL),
    security_incident_flag INTEGER NOT NULL CHECK (security_incident_flag IN (0,1)),
    data_loss_flag INTEGER NOT NULL CHECK (data_loss_flag IN (0,1)),
    critical_flag INTEGER NOT NULL CHECK (critical_flag IN (0,1)),
    risk_flag INTEGER NOT NULL CHECK (risk_flag IN (0,1)),
    high_impact_flag INTEGER NOT NULL CHECK (high_impact_flag IN (0,1)),
    incident_severity REAL NOT NULL CHECK (incident_severity BETWEEN 0 AND 100),
    impact_score INTEGER NOT NULL CHECK (impact_score BETWEEN 0 AND 100),
    source_system TEXT NOT NULL,
    v2_run_id TEXT NOT NULL,
    source_row_number INTEGER NOT NULL CHECK (source_row_number >= 2)
);

CREATE TABLE IF NOT EXISTS fact_ticket_event (
    event_key INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_key INTEGER NOT NULL REFERENCES fact_ticket(ticket_key) ON DELETE CASCADE,
    event_type TEXT NOT NULL CHECK (event_type IN ('Opened','Resolved')),
    event_timestamp_utc TEXT NOT NULL,
    v2_run_id TEXT NOT NULL,
    UNIQUE(ticket_key, event_type)
);

CREATE TABLE IF NOT EXISTS fact_ticket_daily_snapshot (
    snapshot_date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    ticket_key INTEGER NOT NULL REFERENCES fact_ticket(ticket_key) ON DELETE CASCADE,
    status_key INTEGER NOT NULL REFERENCES dim_status(status_key),
    open_flag INTEGER NOT NULL CHECK (open_flag IN (0,1)),
    v2_run_id TEXT NOT NULL,
    PRIMARY KEY(snapshot_date_key, ticket_key)
);

CREATE INDEX IF NOT EXISTS idx_fact_ticket_opened_date ON fact_ticket(opened_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_ticket_region ON fact_ticket(region_key);
CREATE INDEX IF NOT EXISTS idx_fact_ticket_product ON fact_ticket(product_area_key);
CREATE INDEX IF NOT EXISTS idx_fact_ticket_priority ON fact_ticket(priority_key);
CREATE INDEX IF NOT EXISTS idx_fact_ticket_status ON fact_ticket(status_key);
CREATE INDEX IF NOT EXISTS idx_fact_ticket_flags ON fact_ticket(critical_flag, risk_flag, high_impact_flag);
CREATE INDEX IF NOT EXISTS idx_event_timestamp ON fact_ticket_event(event_timestamp_utc);
