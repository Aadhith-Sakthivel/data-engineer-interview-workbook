-- Vol. 1, Chapter 2, Question 22 (label)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT CASE WHEN GROUPING(ship_country) = 1
            THEN 'ALL' ELSE ship_country END AS country,
       CASE WHEN GROUPING(status) = 1
            THEN 'ALL' ELSE status END       AS status_label,
       SUM(order_total)       AS revenue,
       GROUPING(ship_country) AS g_country,
       GROUPING(status)       AS g_status
FROM shop.orders
WHERE ship_country IN ('SG', 'GB')
GROUP BY ROLLUP (ship_country, status)
ORDER BY g_country, country, g_status, status_label;
