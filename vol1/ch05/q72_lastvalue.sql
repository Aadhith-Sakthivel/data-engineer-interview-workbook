-- Vol. 1, Chapter 5, Question 72 (lastvalue)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT *
FROM (
  SELECT order_id, line_no,
         LAST_VALUE(line_no) OVER (
           PARTITION BY order_id ORDER BY line_no)
           AS last_default,
         LAST_VALUE(line_no) OVER (
           PARTITION BY order_id ORDER BY line_no
           ROWS BETWEEN UNBOUNDED PRECEDING
                    AND UNBOUNDED FOLLOWING)
           AS last_full
  FROM shop.order_items
) r
WHERE order_id = 5001
ORDER BY line_no;
