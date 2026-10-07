-- Vol. 1, Chapter 4, Question 58 (scalar_lookup)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: duplicate price rows (Q58). Spark 3.5 rejects at analysis.
SELECT i.order_id, i.line_no,
       (SELECT pp.price
        FROM shop.product_prices pp
        WHERE pp.product_id = i.product_id) AS price
FROM shop.order_items i
ORDER BY i.order_id, i.line_no;
