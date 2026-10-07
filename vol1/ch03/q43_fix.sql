-- Vol. 1, Chapter 3, Question 43 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(DISTINCT o.order_id) AS orders_kept
FROM shop.orders o
LEFT JOIN shop.order_items i
  ON i.order_id = o.order_id
LEFT JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND pp.valid_to = DATE '9999-12-31';
