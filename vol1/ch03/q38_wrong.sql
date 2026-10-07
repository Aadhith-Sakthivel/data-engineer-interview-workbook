-- Vol. 1, Chapter 3, Question 38 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT i.order_id, i.line_no, pp.price
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE)
      BETWEEN pp.valid_from AND pp.valid_to
WHERE i.product_id = 'P2'
ORDER BY i.order_id, pp.price;
