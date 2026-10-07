-- Vol. 1, Chapter 5, Question 71 (running)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT customer_id, order_id, order_total,
       SUM(order_total) OVER (
         PARTITION BY customer_id
         ORDER BY order_ts, order_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_spend,
       COUNT(*) OVER (
         PARTITION BY customer_id
         ORDER BY order_ts, order_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS order_no
FROM shop.orders
WHERE status <> 'CANCELLED'
  AND customer_id IN (101, 102, 105)
ORDER BY customer_id, order_ts, order_id;
