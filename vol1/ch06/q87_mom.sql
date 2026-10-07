-- Vol. 1, Chapter 6, Question 87 (mom)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH months AS (
  SELECT DISTINCT month_start FROM shop.calendar
),
revenue AS (
  SELECT c.month_start, SUM(o.order_total) AS revenue
  FROM shop.orders o
  JOIN shop.calendar c
    ON c.cal_date = CAST(o.order_ts AS DATE)
  WHERE o.status <> 'CANCELLED'
  GROUP BY c.month_start
),
series AS (
  SELECT m.month_start,
         COALESCE(r.revenue, 0.00) AS revenue
  FROM months m
  LEFT JOIN revenue r ON r.month_start = m.month_start
)
SELECT month_start, revenue,
       LAG(revenue) OVER (ORDER BY month_start) AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue)
                        OVER (ORDER BY month_start))
             / NULLIF(LAG(revenue)
                        OVER (ORDER BY month_start), 0), 2)
         AS pct_change
FROM series
ORDER BY month_start;
