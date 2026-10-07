-- Vol. 1, Chapter 7, Question 94 (key conflicts)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT order_id, updated_ts, COUNT(*) AS versions
FROM (SELECT DISTINCT order_id, customer_id, status,
             order_total, updated_ts, op
      FROM shop.order_feed) d
GROUP BY order_id, updated_ts
HAVING COUNT(*) > 1;
