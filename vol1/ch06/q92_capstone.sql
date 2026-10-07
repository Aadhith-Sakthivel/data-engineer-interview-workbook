-- Vol. 1, Chapter 6, Question 92 (capstone)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH march_days AS (
  SELECT DISTINCT e.customer_id, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
  WHERE c.month_start = DATE '2026-03-01'
),
streaks AS (
  SELECT customer_id, COUNT(*) AS len
  FROM (
    SELECT customer_id,
           day_seq - ROW_NUMBER() OVER (
             PARTITION BY customer_id ORDER BY day_seq)
             AS island_key
    FROM march_days
  ) k
  GROUP BY customer_id, island_key
),
stats AS (
  SELECT customer_id,
         COUNT(*)     AS active_days,
         MAX(day_seq) AS last_seq
  FROM march_days
  GROUP BY customer_id
),
longest AS (
  SELECT customer_id, MAX(len) AS longest_streak
  FROM streaks
  GROUP BY customer_id
),
month_end AS (
  SELECT MAX(day_seq) AS end_seq
  FROM shop.calendar
  WHERE month_start = DATE '2026-03-01'
),
baseline AS (
  SELECT PERCENTILE_CONT(0.5)
           WITHIN GROUP (ORDER BY active_days) AS median_days
  FROM stats
)
SELECT s.customer_id, s.active_days, l.longest_streak,
       m.end_seq - s.last_seq AS days_idle,
       CASE
         WHEN m.end_seq - s.last_seq > 14     THEN 'AT_RISK'
         WHEN s.active_days > b.median_days  THEN 'ENGAGED'
         WHEN s.active_days < b.median_days  THEN 'LOW'
         ELSE 'TYPICAL'
       END AS segment
FROM stats s
JOIN longest l ON l.customer_id = s.customer_id
CROSS JOIN month_end m
CROSS JOIN baseline b
ORDER BY s.customer_id;
