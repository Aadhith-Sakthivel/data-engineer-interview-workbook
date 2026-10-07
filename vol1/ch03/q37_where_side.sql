-- Vol. 1, Chapter 3, Question 37 (where_side)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: filters on one side's column after a FULL JOIN (Q37).
WITH o AS (
  SELECT CAST(order_ts AS DATE) AS d, COUNT(*) AS orders
  FROM shop.orders
  GROUP BY CAST(order_ts AS DATE)
),
p AS (
  SELECT CAST(paid_ts AS DATE) AS d, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY CAST(paid_ts AS DATE)
)
SELECT COUNT(*) AS rows_kept
FROM o
FULL OUTER JOIN p ON p.d = o.d
WHERE o.d < DATE '2026-03-09';
