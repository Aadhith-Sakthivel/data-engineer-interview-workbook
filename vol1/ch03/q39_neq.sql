-- Vol. 1, Chapter 3, Question 39 (neq)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: <> misses the NULL-vs-value mismatch (Q39).
SELECT COUNT(*) AS mismatches_with_neq
FROM shop.order_items s
JOIN shop.order_items_tgt t
  ON  t.order_id = s.order_id
  AND t.line_no  = s.line_no
WHERE s.quantity <> t.quantity;
