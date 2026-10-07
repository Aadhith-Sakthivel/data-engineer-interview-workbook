-- Vol. 1, Chapter 7, Question 98 (archive check)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT COUNT(*) AS hist_rows,
       COUNT(DISTINCT feed_id) AS distinct_ids
FROM shop.order_feed_hist;
