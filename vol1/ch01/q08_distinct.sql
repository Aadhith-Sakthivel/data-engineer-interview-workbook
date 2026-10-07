-- Vol. 1, Chapter 1, Question 8 (distinct)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT DISTINCT loyalty_tier
FROM shop.customers
ORDER BY loyalty_tier;
