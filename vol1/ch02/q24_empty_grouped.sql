-- Vol. 1, Chapter 2, Question 24 (empty_grouped)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country, COUNT(*) AS n
FROM shop.orders
WHERE ship_country = 'FR'
GROUP BY ship_country;
