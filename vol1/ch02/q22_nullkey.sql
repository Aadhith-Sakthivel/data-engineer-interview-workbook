-- Vol. 1, Chapter 2, Question 22 (nullkey)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT loyalty_tier, COUNT(*) AS customers,
       GROUPING(loyalty_tier) AS is_total
FROM shop.customers
GROUP BY ROLLUP (loyalty_tier)
ORDER BY GROUPING(loyalty_tier), loyalty_tier;
