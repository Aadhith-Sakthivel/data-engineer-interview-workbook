-- Vol. 1, Chapter 1, Question 13 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, promo_code
FROM shop.orders
WHERE promo_code LIKE '%_%'
ORDER BY order_id;
