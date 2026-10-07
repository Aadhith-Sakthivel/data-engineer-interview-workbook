-- Vol. 1, Chapter 6, Question 89 (median)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT
  PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY order_total)
    AS median_cont,
  PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY order_total)
    AS median_disc,
  PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY order_total)
    AS p90_cont,
  ROUND(AVG(order_total), 2) AS mean_total
FROM shop.orders
WHERE status <> 'CANCELLED';
