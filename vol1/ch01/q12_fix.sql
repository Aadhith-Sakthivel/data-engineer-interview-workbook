-- Vol. 1, Chapter 1, Question 12 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, order_ts
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
ORDER BY order_id;
