-- Vol. 1, Chapter 6, Question 83 (sessions)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
),
flagged AS (
  SELECT customer_id, event_id, event_ts,
         CASE
           WHEN prev_ts IS NULL THEN 1
           WHEN event_ts > prev_ts + INTERVAL '30' MINUTE
             THEN 1
           ELSE 0
         END AS new_session
  FROM seq
)
SELECT event_id, event_ts, new_session,
       SUM(new_session) OVER (
         PARTITION BY customer_id
         ORDER BY event_ts, event_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS session_no
FROM flagged
WHERE customer_id = 101
ORDER BY event_ts, event_id;
