-- Vol. 1, Chapter 4, Question 58 (join_lookup)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS rows_out
FROM shop.order_items i
JOIN shop.product_prices pp
  ON pp.product_id = i.product_id;
