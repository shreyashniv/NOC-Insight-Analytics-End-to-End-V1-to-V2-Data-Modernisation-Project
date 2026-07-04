CREATE VIEW ticket_summary AS
SELECT 
    region,
    priority,
    COUNT(*) AS total_tickets
FROM tickets
GROUP BY region, priority;