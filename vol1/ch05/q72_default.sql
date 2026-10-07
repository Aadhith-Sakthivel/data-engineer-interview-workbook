-- Vol. 1, Chapter 5, Question 72 (default)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Contrasts the default RANGE frame (peers) with an explicit ROWS frame (Q72).
SELECT *
FROM (
  SELECT order_id, line_no, quantity,
         SUM(quantity) OVER (ORDER BY order_id)
           AS default_frame,
         SUM(quantity) OVER (
           ORDER BY order_id, line_no
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS rows_frame
  FROM shop.order_items
) r
WHERE order_id <= 5003
ORDER BY order_id, line_no;
