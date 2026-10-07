-- Vol. 1, Chapter 7, Question 108 (capstone: stage batch (run q99_drop first))
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
CREATE TABLE shop.order_batch AS
WITH wm AS (
  SELECT MAX(loaded_through) AS hwm
  FROM shop.load_audit
  WHERE table_name = 'shop.orders'
),
w AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY f.order_id
           ORDER BY f.updated_ts DESC, f.feed_id DESC) AS rn
  FROM shop.order_feed f
  CROSS JOIN wm
  WHERE f.updated_ts >= wm.hwm - INTERVAL '1' DAY
    AND f.updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
    AND f.order_id IS NOT NULL
)
SELECT order_id, customer_id, status, order_total,
       updated_ts, op
FROM w
WHERE rn = 1;
