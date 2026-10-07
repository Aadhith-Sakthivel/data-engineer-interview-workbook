-- Vol. 1, Chapter 6, Question 81 (nodistinct)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: no DISTINCT; streak becomes 5 (Q81).
WITH event_days AS (
  SELECT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
keyed AS (
  SELECT customer_id,
         day_seq - ROW_NUMBER() OVER (
           PARTITION BY customer_id ORDER BY day_seq)
           AS island_key
  FROM event_days
)
SELECT customer_id, MAX(n) AS longest_streak
FROM (SELECT customer_id, island_key, COUNT(*) AS n
      FROM keyed
      GROUP BY customer_id, island_key) i
WHERE customer_id = 101
GROUP BY customer_id;
