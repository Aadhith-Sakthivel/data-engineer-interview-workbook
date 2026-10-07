-- Vol. 1, Chapter 3, Question 32 (notexists)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT o.order_id, o.status
FROM shop.orders o
WHERE NOT EXISTS (
        SELECT 1
        FROM shop.payments p
        WHERE p.order_id = o.order_id)
ORDER BY o.order_id;
