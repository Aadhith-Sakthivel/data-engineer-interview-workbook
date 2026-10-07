-- Vol. 1, Chapter 6, Question 79 (gaps)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
gaps AS (
  SELECT customer_id, cal_date,
         LAG(cal_date) OVER w AS prev_date,
         day_seq - LAG(day_seq) OVER w AS gap_days
  FROM active_days
  WINDOW w AS (PARTITION BY customer_id ORDER BY day_seq)
)
SELECT customer_id, prev_date, cal_date, gap_days
FROM gaps
WHERE gap_days > 14
ORDER BY customer_id, cal_date;
