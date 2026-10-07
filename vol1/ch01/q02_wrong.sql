-- Vol. 1, Chapter 1, Question 2 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, ship_country, status
FROM shop.orders
WHERE ship_country = 'IN' OR ship_country = 'SG'
  AND status = 'SHIPPED'
ORDER BY order_id;
