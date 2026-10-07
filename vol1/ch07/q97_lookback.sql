-- Vol. 1, Chapter 7, Question 97 (lookback rows)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
WITH wm AS (
  SELECT MAX(loaded_through) AS hwm
  FROM shop.load_audit
  WHERE table_name = 'shop.orders'
)
SELECT f.feed_id, f.order_id, f.updated_ts,
       CASE WHEN t.order_id IS NULL THEN 'NEW'
            ELSE 'LOADED' END AS in_target
FROM shop.order_feed f
CROSS JOIN wm
LEFT JOIN shop.dw_orders t
  ON  t.order_id   = f.order_id
  AND t.updated_ts = f.updated_ts
WHERE f.updated_ts >= wm.hwm - INTERVAL '1' DAY
  AND f.updated_ts <  wm.hwm
ORDER BY f.feed_id;
