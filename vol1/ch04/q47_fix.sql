-- Vol. 1, Chapter 4, Question 47 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ROUND(AVG(order_count), 2) AS avg_orders,
       MAX(order_count)           AS max_orders
FROM (
  SELECT customer_id, COUNT(*) AS order_count
  FROM shop.orders
  GROUP BY customer_id
) per_customer;
