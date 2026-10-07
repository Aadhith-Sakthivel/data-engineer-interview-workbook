-- Vol. 1, Chapter 4, Question 46 (max)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id
FROM shop.orders
WHERE order_total > (SELECT MAX(order_total)
                     FROM shop.orders
                     WHERE ship_country = 'SG')
ORDER BY order_id;
