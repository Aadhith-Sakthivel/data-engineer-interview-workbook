-- Vol. 1, Chapter 2, Question 24 (empty)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n, SUM(order_total) AS s,
       AVG(order_total) AS a, MAX(order_total) AS m
FROM shop.orders
WHERE ship_country = 'FR';
