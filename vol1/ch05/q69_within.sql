-- Vol. 1, Chapter 5, Question 69 (within)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, order_id, order_ts,
         LAG(order_ts) OVER (PARTITION BY customer_id
                             ORDER BY order_ts, order_id)
           AS prev_ts,
         LEAD(order_id) OVER (PARTITION BY customer_id
                              ORDER BY order_ts, order_id)
           AS next_order
  FROM shop.orders
)
SELECT customer_id, order_id, next_order,
       CASE
         WHEN prev_ts IS NULL THEN NULL
         WHEN order_ts < prev_ts + INTERVAL '21' DAY
           THEN 'Y' ELSE 'N'
       END AS within_21_days
FROM seq
WHERE customer_id IN (101, 102, 108)
ORDER BY customer_id, order_ts, order_id;
