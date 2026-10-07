-- Vol. 1, Chapter 7, Question 95 (no NULL rule, intentionally incorrect)
-- Dialect: Result differs: PostgreSQL feed 11, Spark feed 8.
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
)
SELECT order_id, feed_id, status, updated_ts
FROM ranked
WHERE rn = 1 AND order_id = 5009;
