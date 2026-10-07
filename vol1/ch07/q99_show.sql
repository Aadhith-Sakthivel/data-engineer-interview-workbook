-- Vol. 1, Chapter 7, Question 99 (batch labels)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT order_id, status, order_total, change_type
FROM shop.order_batch
ORDER BY order_id;
