-- Vol. 1, Chapter 4, Question 45 (select)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, order_total,
       ROUND(order_total
             - (SELECT AVG(order_total) FROM shop.orders), 2)
         AS vs_average
FROM shop.orders
WHERE ship_country = 'GB'
ORDER BY order_id;
