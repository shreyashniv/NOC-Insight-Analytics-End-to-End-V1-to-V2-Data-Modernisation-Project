-- Independent reference definitions for the retained V1 KPI set.
-- Execute each SELECT separately against an export loaded as `tickets`.

SELECT 'TOTAL_TICKETS' AS kpi_id, '' AS dimension_value, COUNT(*) AS value FROM tickets;

SELECT 'TICKETS_BY_PRIORITY' AS kpi_id, priority AS dimension_value, COUNT(*) AS value
FROM tickets GROUP BY priority ORDER BY priority;

SELECT 'TICKETS_BY_REGION' AS kpi_id, region AS dimension_value, COUNT(*) AS value
FROM tickets GROUP BY region ORDER BY region;

SELECT 'TICKETS_BY_PRODUCT_AREA' AS kpi_id, product_area AS dimension_value, COUNT(*) AS value
FROM tickets GROUP BY product_area ORDER BY product_area;

SELECT 'TICKETS_BY_REGION_PRIORITY' AS kpi_id,
       region || '|' || priority AS dimension_value,
       COUNT(*) AS value
FROM tickets GROUP BY region, priority ORDER BY region, priority;

