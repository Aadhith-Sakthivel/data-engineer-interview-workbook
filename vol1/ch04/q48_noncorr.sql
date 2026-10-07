-- Vol. 1, Chapter 4, Question 48 (noncorr)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: not correlated (Q48).
SELECT c.customer_id,
       (SELECT MAX(o.order_ts)
        FROM shop.orders o) AS last_order_ts
FROM shop.customers c
ORDER BY c.customer_id;
