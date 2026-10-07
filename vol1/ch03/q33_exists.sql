-- Vol. 1, Chapter 3, Question 33 (exists)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.customer_id, c.full_name
FROM shop.customers c
WHERE EXISTS (
        SELECT 1
        FROM shop.orders o
        JOIN shop.payments p ON p.order_id = o.order_id
        WHERE o.customer_id = c.customer_id
          AND p.method = 'CARD')
ORDER BY c.customer_id;
