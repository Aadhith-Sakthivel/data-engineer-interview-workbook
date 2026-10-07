-- Vol. 1, Chapter 2, Question 15 (fix)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country, status, COUNT(*) AS orders
FROM shop.orders
GROUP BY ship_country, status
ORDER BY ship_country, status;
