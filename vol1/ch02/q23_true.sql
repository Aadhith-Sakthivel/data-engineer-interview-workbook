-- Vol. 1, Chapter 2, Question 23 (true)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(DISTINCT customer_id) AS monthly_customers
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00';
