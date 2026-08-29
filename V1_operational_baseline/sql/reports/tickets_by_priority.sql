SELECT
    'TICKETS_BY_PRIORITY' AS kpi_id,
    'priority' AS dimension,
    priority AS dimension_value,
    COUNT(*) AS value
FROM tickets
GROUP BY priority
ORDER BY priority;

