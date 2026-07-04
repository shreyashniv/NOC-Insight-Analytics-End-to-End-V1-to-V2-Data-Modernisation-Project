-- Total tickets
SELECT COUNT(*) FROM tickets;

-- Tickets by priority
SELECT priority, COUNT(*) 
FROM tickets
GROUP BY priority;

-- Tickets by region
SELECT region, COUNT(*) 
FROM tickets
GROUP BY region;