-- Vol. 1, Chapter 5, Question 59 (window)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, customer_id, order_total,
       SUM(order_total) OVER (PARTITION BY customer_id)
         AS customer_total
FROM shop.orders
WHERE customer_id IN (101, 102)
ORDER BY customer_id, order_id;
