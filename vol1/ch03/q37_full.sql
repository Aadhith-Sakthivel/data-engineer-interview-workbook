-- Vol. 1, Chapter 3, Question 37 (full)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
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
SELECT COALESCE(o.d, p.d)     AS activity_date,
       COALESCE(o.orders, 0) AS orders,
       COALESCE(p.paid, 0)   AS paid
FROM o
FULL OUTER JOIN p ON p.d = o.d
WHERE COALESCE(o.d, p.d) < DATE '2026-03-09'
ORDER BY activity_date;
