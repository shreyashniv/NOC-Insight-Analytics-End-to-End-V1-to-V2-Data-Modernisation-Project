PRAGMA foreign_keys = ON;

CREATE TABLE tickets (
    ticket_id TEXT NOT NULL PRIMARY KEY,
    region TEXT NOT NULL CHECK (region IN ('North', 'South', 'East', 'West')),
    product_area TEXT NOT NULL CHECK (product_area IN ('Core Network', 'Mobile', 'Broadband', 'Cloud')),
    priority TEXT NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    downtime_minutes REAL NOT NULL CHECK (downtime_minutes >= 0),
    customers_affected INTEGER NOT NULL CHECK (customers_affected >= 0),
    CHECK (ticket_id GLOB 'NOC-[0-9][0-9][0-9][0-9][0-9][0-9]')
);

CREATE INDEX idx_tickets_priority ON tickets(priority);
CREATE INDEX idx_tickets_region ON tickets(region);
CREATE INDEX idx_tickets_product_area ON tickets(product_area);

