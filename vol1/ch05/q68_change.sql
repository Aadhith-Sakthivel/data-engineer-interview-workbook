-- Vol. 1, Chapter 5, Question 68 (change)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, order_id, order_total,
         LAG(order_total) OVER (PARTITION BY customer_id
                                ORDER BY order_ts, order_id)
           AS prev_total
  FROM shop.orders
  WHERE status <> 'CANCELLED'
)
SELECT customer_id, order_id, order_total, prev_total,
       order_total - prev_total AS change,
       CASE
         WHEN prev_total IS NULL        THEN 'FIRST'
         WHEN order_total > prev_total THEN 'UP'
         WHEN order_total < prev_total THEN 'DOWN'
         ELSE 'SAME'
       END AS direction
FROM seq
ORDER BY customer_id, order_id;
