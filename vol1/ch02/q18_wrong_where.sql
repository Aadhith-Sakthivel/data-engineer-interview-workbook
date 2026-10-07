-- Vol. 1, Chapter 2, Question 18 (wrong_where)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE SUM(order_total) > 1000
GROUP BY ship_country;
