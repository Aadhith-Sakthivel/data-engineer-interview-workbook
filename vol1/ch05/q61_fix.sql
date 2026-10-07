-- Vol. 1, Chapter 5, Question 61 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH w AS (
  SELECT order_id, customer_id, order_total,
         AVG(order_total) OVER (PARTITION BY customer_id)
           AS customer_avg
  FROM shop.orders
)
SELECT order_id, customer_id, order_total,
       ROUND(customer_avg, 2) AS customer_avg
FROM w
WHERE order_total > customer_avg
ORDER BY order_id;
