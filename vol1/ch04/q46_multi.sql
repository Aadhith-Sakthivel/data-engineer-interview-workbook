-- Vol. 1, Chapter 4, Question 46 (multi)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: the subquery returns 3 rows (Q46).
SELECT order_id
FROM shop.orders
WHERE order_total > (SELECT order_total
                     FROM shop.orders
                     WHERE ship_country = 'SG');
