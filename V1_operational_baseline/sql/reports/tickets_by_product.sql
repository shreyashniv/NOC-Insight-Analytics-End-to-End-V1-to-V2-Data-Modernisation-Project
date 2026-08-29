SELECT
    'TICKETS_BY_PRODUCT_AREA' AS kpi_id,
    'product_area' AS dimension,
    product_area AS dimension_value,
    COUNT(*) AS value
FROM tickets
GROUP BY product_area
ORDER BY product_area;

