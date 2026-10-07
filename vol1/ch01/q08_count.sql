-- Vol. 1, Chapter 1, Question 8 (count)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(DISTINCT loyalty_tier) AS tier_count
FROM shop.customers;
