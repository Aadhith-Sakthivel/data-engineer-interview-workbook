-- Vol. 1, Chapter 4, prose claim check, Question 51 (order_avg)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ROUND(AVG(order_total), 2) AS avg_order
FROM shop.orders
WHERE status <> 'CANCELLED';
