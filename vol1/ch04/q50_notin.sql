-- Vol. 1, Chapter 4, Question 50 (notin)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: drops payment 7008 (outer NULL) (Q50).
SELECT payment_id
FROM shop.payments
WHERE order_id NOT IN (SELECT order_id
                       FROM shop.orders
                       WHERE status = 'CANCELLED')
ORDER BY payment_id;
