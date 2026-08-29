SELECT p.product_area_name AS product_area, COUNT(*) AS ticket_count
FROM fact_ticket f JOIN dim_product_area p ON p.product_area_key=f.product_area_key
GROUP BY p.product_area_name ORDER BY p.product_area_name;

