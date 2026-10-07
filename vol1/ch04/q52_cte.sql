-- Vol. 1, Chapter 4, Question 52 (cte)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH customer_avg AS (
  SELECT customer_id, AVG(order_total) AS avg_total
  FROM shop.orders
  GROUP BY customer_id
)
SELECT o.order_id, o.customer_id, o.order_total,
       ROUND(ca.avg_total, 2) AS customer_avg
FROM shop.orders o
JOIN customer_avg ca
  ON ca.customer_id = o.customer_id
WHERE o.order_total > ca.avg_total
ORDER BY o.order_id;
