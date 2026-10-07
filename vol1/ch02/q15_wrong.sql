-- Vol. 1, Chapter 2, Question 15 (wrong)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT ship_country, status, COUNT(*) AS orders
FROM shop.orders
GROUP BY ship_country;
