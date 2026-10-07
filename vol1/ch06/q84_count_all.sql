-- Vol. 1, Chapter 6, Question 84 (count_all)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
)
SELECT COUNT(*) AS sessions
FROM seq
WHERE prev_ts IS NULL
   OR event_ts > prev_ts + INTERVAL '30' MINUTE;
