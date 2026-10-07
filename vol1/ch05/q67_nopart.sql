-- Vol. 1, Chapter 5, Question 67 (nopart)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: LAG crosses customers (Q67).
SELECT customer_id, order_id,
       LAG(order_total) OVER (ORDER BY order_ts, order_id)
         AS prev_total
FROM shop.orders
WHERE customer_id IN (101, 103, 104)
ORDER BY order_ts, order_id;
