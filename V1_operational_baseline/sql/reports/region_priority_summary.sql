SELECT
    'TICKETS_BY_REGION_PRIORITY' AS kpi_id,
    'region|priority' AS dimension,
    region || '|' || priority AS dimension_value,
    COUNT(*) AS value
FROM tickets
GROUP BY region, priority
ORDER BY region, priority;

