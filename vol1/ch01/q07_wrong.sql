-- Vol. 1, Chapter 1, Question 7 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, discount_amount
FROM shop.orders
ORDER BY discount_amount DESC
LIMIT 2;
