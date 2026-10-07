-- Vol. 1, Chapter 5, Question 60 (wrongfilter)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: WHERE shrinks the window (Q60).
SELECT order_id,
       SUM(order_total) OVER () AS grand_total
FROM shop.orders
WHERE order_id IN (5001, 5007, 5012)
ORDER BY order_id;
