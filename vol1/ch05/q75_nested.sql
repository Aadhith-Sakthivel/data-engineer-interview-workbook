-- Vol. 1, Chapter 5, Question 75 (nested)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       SUM(order_total) AS revenue,
       ROUND(100.0 * SUM(order_total)
             / SUM(SUM(order_total)) OVER (), 2) AS pct
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
ORDER BY revenue DESC;
