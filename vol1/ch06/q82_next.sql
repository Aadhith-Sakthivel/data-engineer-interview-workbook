-- Vol. 1, Chapter 6, Question 82 (next)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, event_id, event_type,
         LEAD(event_type) OVER (PARTITION BY customer_id
                                ORDER BY event_ts, event_id)
           AS next_type
  FROM shop.customer_events
)
SELECT customer_id, event_id AS cart_event
FROM seq
WHERE event_type = 'CART'
  AND next_type  = 'PURCHASE'
ORDER BY customer_id;
