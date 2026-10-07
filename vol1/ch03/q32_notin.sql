-- Vol. 1, Chapter 3, Question 32 (notin)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: returns no rows because payments contains a NULL order_id (Q32).
SELECT order_id
FROM shop.orders
WHERE order_id NOT IN (SELECT order_id FROM shop.payments)
ORDER BY order_id;
