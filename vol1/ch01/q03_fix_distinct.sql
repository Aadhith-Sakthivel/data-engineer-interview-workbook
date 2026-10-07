-- Vol. 1, Chapter 1, Question 3 (fix_distinct)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT customer_id, loyalty_tier
FROM shop.customers
WHERE loyalty_tier IS DISTINCT FROM 'GOLD'
ORDER BY customer_id;
