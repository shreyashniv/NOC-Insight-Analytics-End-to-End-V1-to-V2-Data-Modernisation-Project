SELECT r.region_name AS region, p.priority_code AS priority, COUNT(*) AS ticket_count
FROM fact_ticket f
JOIN dim_region r ON r.region_key=f.region_key
JOIN dim_priority p ON p.priority_key=f.priority_key
GROUP BY r.region_name, p.priority_code
ORDER BY r.region_name, p.priority_code;

