SELECT r.region_name AS region, COUNT(*) AS ticket_count
FROM fact_ticket f JOIN dim_region r ON r.region_key=f.region_key
GROUP BY r.region_name ORDER BY r.region_name;

