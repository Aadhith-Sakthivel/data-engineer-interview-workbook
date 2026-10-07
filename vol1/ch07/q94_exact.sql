-- Vol. 1, Chapter 7, Question 94 (exact duplicates)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT order_id, updated_ts, status, COUNT(*) AS copies
FROM shop.order_feed
GROUP BY order_id, customer_id, status, order_total,
         updated_ts, op
HAVING COUNT(*) > 1;
