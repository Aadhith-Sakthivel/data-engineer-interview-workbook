-- Vol. 1, Chapter 2, Question 19 (filter)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       COUNT(*) FILTER (WHERE status = 'CANCELLED') AS cancelled
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
