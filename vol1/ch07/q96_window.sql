-- Vol. 1, Chapter 7, Question 96 (half-open watermark window)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT feed_id, order_id, updated_ts
FROM shop.order_feed
WHERE updated_ts >= (SELECT MAX(loaded_through)
                     FROM shop.load_audit
                     WHERE table_name = 'shop.orders')
  AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
ORDER BY updated_ts, feed_id;
