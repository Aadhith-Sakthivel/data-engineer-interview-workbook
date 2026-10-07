-- Vol. 1, Chapter 4, Question 46 (empty)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Empty scalar subquery evaluates to NULL; returns 0 (Q46).
SELECT COUNT(*) AS n
FROM shop.orders
WHERE order_total > (SELECT order_total
                     FROM shop.orders
                     WHERE ship_country = 'FR');
