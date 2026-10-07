-- Vol. 1, Chapter 7, Question 99 (stage the batch (run DROP first))
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
CREATE TABLE shop.order_batch AS
WITH w AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
  WHERE updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
    AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
)
SELECT w.order_id, w.customer_id, w.status, w.order_total,
       w.updated_ts, w.op,
       CASE WHEN w.op = 'D'         THEN 'DELETE'
            WHEN t.order_id IS NULL THEN 'INSERT'
            WHEN t.customer_id IS DISTINCT FROM w.customer_id
              OR t.status      IS DISTINCT FROM w.status
              OR t.order_total IS DISTINCT FROM w.order_total
                 THEN 'UPDATE'
            ELSE 'UNCHANGED'
       END AS change_type
FROM w
LEFT JOIN shop.dw_orders t ON t.order_id = w.order_id
WHERE w.rn = 1;
