-- Vol. 1, Chapter 5, Question 59 (group)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT customer_id, SUM(order_total) AS customer_total
FROM shop.orders
GROUP BY customer_id
ORDER BY customer_id;
