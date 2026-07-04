CREATE TABLE tickets (
    ticket_id BIGINT PRIMARY KEY,
    region TEXT,
    product_area TEXT,
    priority TEXT,
    downtime_min INT,
    customers_affected INT
);