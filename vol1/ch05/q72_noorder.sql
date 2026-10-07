-- Vol. 1, Chapter 5, Question 72 (noorder)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, line_no,
       SUM(quantity) OVER () AS no_order_by
FROM shop.order_items
WHERE order_id = 5001
ORDER BY line_no;
