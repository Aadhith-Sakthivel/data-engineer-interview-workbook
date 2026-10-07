-- Vol. 1, Chapter 7, Question 95 (latest version per key)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
  WHERE updated_ts IS NOT NULL
)
SELECT order_id, feed_id, status, updated_ts
FROM ranked
WHERE rn = 1 AND order_id IN (5009, 5011, 5012)
ORDER BY order_id;
