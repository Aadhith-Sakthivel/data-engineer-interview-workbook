-- Vol. 1, Chapter 6, Question 92 (median)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH march_days AS (
  SELECT DISTINCT e.customer_id, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
  WHERE c.month_start = DATE '2026-03-01'
)
SELECT PERCENTILE_CONT(0.5)
         WITHIN GROUP (ORDER BY active_days) AS median_days
FROM (SELECT customer_id, COUNT(*) AS active_days
      FROM march_days GROUP BY customer_id) s;
