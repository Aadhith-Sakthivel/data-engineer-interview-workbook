-- Vol. 1, Chapter 2, Question 16 (profile)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT country_code,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(loyalty_tier) / COUNT(*), 1)
         AS pct_with_tier
FROM shop.customers
GROUP BY country_code
ORDER BY country_code;
