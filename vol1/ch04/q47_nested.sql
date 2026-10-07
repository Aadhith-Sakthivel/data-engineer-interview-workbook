-- Vol. 1, Chapter 4, Question 47 (nested)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: nested aggregates (Q47).
SELECT AVG(COUNT(*)) AS avg_orders
FROM shop.orders
GROUP BY customer_id;
