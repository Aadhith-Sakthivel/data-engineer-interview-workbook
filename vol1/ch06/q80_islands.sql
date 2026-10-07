-- Vol. 1, Chapter 6, Question 80 (islands)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
keyed AS (
  SELECT customer_id, cal_date,
         day_seq - ROW_NUMBER() OVER (
           PARTITION BY customer_id ORDER BY day_seq)
           AS island_key
  FROM active_days
)
SELECT customer_id,
       MIN(cal_date) AS start_date,
       MAX(cal_date) AS end_date,
       COUNT(*)      AS days
FROM keyed
WHERE customer_id IN (101, 102)
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
