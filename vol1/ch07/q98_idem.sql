-- Vol. 1, Chapter 7, Question 98 (idempotent append)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
INSERT INTO shop.order_feed_hist
SELECT f.*
FROM shop.order_feed f
WHERE f.landed_ts >= TIMESTAMP '2026-04-01 00:00:00'
  AND NOT EXISTS (SELECT 1
                  FROM shop.order_feed_hist h
                  WHERE h.feed_id = f.feed_id);
