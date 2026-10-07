-- Vol. 1, Chapter 4, Question 50 (notexists)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT p.payment_id
FROM shop.payments p
WHERE NOT EXISTS (
        SELECT 1
        FROM shop.orders o
        WHERE o.order_id = p.order_id
          AND o.status   = 'CANCELLED')
ORDER BY p.payment_id;
