-- Vol. 1, Chapter 6, Question 80 (steps)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
)
SELECT cal_date, day_seq,
       ROW_NUMBER() OVER (ORDER BY day_seq) AS rn,
       day_seq - ROW_NUMBER() OVER (ORDER BY day_seq)
         AS island_key
FROM active_days
WHERE customer_id = 101
ORDER BY day_seq;
