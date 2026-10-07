-- Vol. 1, Chapter 3, Question 36 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS compared,
       SUM(CASE WHEN s.quantity IS DISTINCT FROM t.quantity
                THEN 1 ELSE 0 END) AS mismatches
FROM shop.order_items s
JOIN shop.order_items_tgt t
  ON  t.order_id = s.order_id
  AND t.line_no  = s.line_no;
