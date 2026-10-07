-- Vol. 1, Chapter 2, Question 18 (fix)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
HAVING SUM(order_total) > 1000
ORDER BY revenue DESC;
