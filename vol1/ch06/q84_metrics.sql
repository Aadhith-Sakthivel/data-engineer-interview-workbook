-- Vol. 1, Chapter 6, Question 84 (metrics)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
),
sessioned AS (
  SELECT customer_id, event_id, event_ts,
         SUM(CASE
               WHEN prev_ts IS NULL THEN 1
               WHEN event_ts > prev_ts + INTERVAL '30' MINUTE
                 THEN 1
               ELSE 0
             END) OVER (
           PARTITION BY customer_id
           ORDER BY event_ts, event_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS session_no
  FROM seq
)
SELECT session_no,
       MIN(event_ts) AS started_at,
       MAX(event_ts) AS ended_at,
       COUNT(*)      AS events
FROM sessioned
WHERE customer_id = 101
GROUP BY customer_id, session_no
ORDER BY customer_id, session_no;
