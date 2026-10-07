-- Vol. 1, Chapter 5, Question 61 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: window function in WHERE (Q61).
SELECT order_id, order_total
FROM shop.orders
WHERE order_total >
      AVG(order_total) OVER (PARTITION BY customer_id);
