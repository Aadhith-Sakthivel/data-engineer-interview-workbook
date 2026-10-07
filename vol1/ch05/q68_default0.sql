-- Vol. 1, Chapter 5, Question 68 (default0)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: LAG default 0 invents a previous order (Q68).
SELECT order_id,
       order_total - LAG(order_total, 1, 0)
         OVER (PARTITION BY customer_id
               ORDER BY order_ts, order_id) AS change
FROM shop.orders
WHERE order_id = 5001;
