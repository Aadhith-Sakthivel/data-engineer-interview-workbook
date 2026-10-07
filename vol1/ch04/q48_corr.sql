-- Vol. 1, Chapter 4, Question 48 (corr)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.customer_id,
       (SELECT MAX(o.order_ts)
        FROM shop.orders o
        WHERE o.customer_id = c.customer_id) AS last_order_ts
FROM shop.customers c
ORDER BY c.customer_id;
