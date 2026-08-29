SELECT
    'TICKETS_BY_REGION' AS kpi_id,
    'region' AS dimension,
    region AS dimension_value,
    COUNT(*) AS value
FROM tickets
GROUP BY region
ORDER BY region;

