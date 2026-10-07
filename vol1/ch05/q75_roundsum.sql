-- Vol. 1, Chapter 5, Question 75 (roundsum)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH spend AS (
  SELECT customer_id, SUM(order_total) AS spend
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  GROUP BY customer_id
),
pct AS (
  SELECT ROUND(100.0 * spend / SUM(spend) OVER (), 1) AS p
  FROM spend
)
SELECT SUM(p) AS sum_of_rounded FROM pct;
