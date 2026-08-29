SELECT p.priority_code AS priority, COUNT(*) AS ticket_count
FROM fact_ticket f JOIN dim_priority p ON p.priority_key=f.priority_key
GROUP BY p.priority_code ORDER BY p.priority_code;

