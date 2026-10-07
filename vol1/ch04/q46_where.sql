-- Vol. 1, Chapter 4, Question 46 (where)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, order_total
FROM shop.orders
WHERE order_total > (SELECT AVG(order_total)
                     FROM shop.orders)
ORDER BY order_id;
