-- Vol. 1, Chapter 3, Question 38 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT i.order_id, i.line_no, i.quantity, pp.price,
       i.quantity * pp.price AS line_value
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE) >= pp.valid_from
  AND CAST(o.order_ts AS DATE) <  pp.valid_to
WHERE i.product_id = 'P2'
ORDER BY i.order_id;
