-- Vol. 1, Chapter 3, Question 44 (left)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n, COUNT(pp.price) AS priced
FROM shop.order_items i
LEFT JOIN (SELECT * FROM shop.product_prices WHERE 1 = 0) pp
  ON pp.product_id = i.product_id;
