-- Vol. 1, Chapter 7, Question 98 (non-idempotent append, intentionally incorrect)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
INSERT INTO shop.order_feed_hist
SELECT * FROM shop.order_feed
WHERE landed_ts >= TIMESTAMP '2026-04-01 00:00:00';
