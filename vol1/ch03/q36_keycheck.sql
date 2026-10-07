-- Vol. 1, Chapter 3, Question 36 (keycheck)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, line_no, COUNT(*) AS n
FROM shop.order_items
GROUP BY order_id, line_no
HAVING COUNT(*) > 1;
