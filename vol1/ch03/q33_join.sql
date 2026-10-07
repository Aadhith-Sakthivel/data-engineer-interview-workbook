-- Vol. 1, Chapter 3, Question 33 (join)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Returns duplicate customers; contrast with q33_exists (Q33).
SELECT c.customer_id, c.full_name
FROM shop.customers c
JOIN shop.orders o   ON o.customer_id = c.customer_id
JOIN shop.payments p ON p.order_id = o.order_id
WHERE p.method = 'CARD'
ORDER BY c.customer_id;
