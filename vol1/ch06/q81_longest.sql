-- Vol. 1, Chapter 6, Question 81 (longest)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
islands AS (
  SELECT customer_id,
         MIN(cal_date) AS start_date,
         COUNT(*)      AS days
  FROM (
    SELECT customer_id, cal_date,
           day_seq - ROW_NUMBER() OVER (
             PARTITION BY customer_id ORDER BY day_seq)
             AS island_key
    FROM active_days
  ) k
  GROUP BY customer_id, island_key
),
ranked AS (
  SELECT customer_id, start_date, days,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY days DESC,
                                     start_date) AS rn
  FROM islands
)
SELECT customer_id, days AS longest_streak, start_date
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
