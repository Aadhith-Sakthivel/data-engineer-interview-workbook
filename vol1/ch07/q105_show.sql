-- Vol. 1, Chapter 7, Question 105 (result)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT order_id, status, deleted_ts
FROM shop.dw_orders
WHERE deleted_ts IS NOT NULL;
