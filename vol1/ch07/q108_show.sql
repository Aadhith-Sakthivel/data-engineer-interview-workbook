-- Vol. 1, Chapter 7, Question 108 (capstone: result)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT order_id, status, updated_ts, deleted_ts
FROM shop.dw_orders
WHERE updated_ts >= TIMESTAMP '2026-03-31 20:00:00'
   OR deleted_ts IS NOT NULL
ORDER BY order_id;
