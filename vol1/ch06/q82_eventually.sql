-- Vol. 1, Chapter 6, Question 82 (eventually)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.customer_id, c.event_id AS cart_event
FROM shop.customer_events c
WHERE c.event_type = 'CART'
  AND EXISTS (
        SELECT 1
        FROM shop.customer_events p
        WHERE p.customer_id = c.customer_id
          AND p.event_type  = 'PURCHASE'
          AND p.event_ts   >= c.event_ts
          AND p.event_ts    < c.event_ts + INTERVAL '1' HOUR
          AND p.event_id   <> c.event_id)
ORDER BY c.customer_id;
