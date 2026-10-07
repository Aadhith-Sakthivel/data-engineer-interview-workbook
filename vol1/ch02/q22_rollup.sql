-- Vol. 1, Chapter 2, Question 22 (rollup)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country, status,
       SUM(order_total) AS revenue,
       GROUPING(ship_country) AS g_country,
       GROUPING(status)       AS g_status
FROM shop.orders
WHERE ship_country IN ('SG', 'GB')
GROUP BY ROLLUP (ship_country, status)
ORDER BY GROUPING(ship_country), ship_country,
         GROUPING(status), status;
