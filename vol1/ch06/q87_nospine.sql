-- Vol. 1, Chapter 6, Question 87 (nospine)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: LAG skips missing months (Q87).
WITH revenue AS (
  SELECT c.month_start, SUM(o.order_total) AS revenue
  FROM shop.orders o
  JOIN shop.calendar c
    ON c.cal_date = CAST(o.order_ts AS DATE)
  WHERE o.status <> 'CANCELLED'
  GROUP BY c.month_start
)
SELECT month_start, revenue,
       LAG(revenue) OVER (ORDER BY month_start) AS prev_revenue
FROM revenue
ORDER BY month_start;
