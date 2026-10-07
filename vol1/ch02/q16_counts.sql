-- Vol. 1, Chapter 2, Question 16 (counts)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*)                     AS all_rows,
       COUNT(email)                 AS with_email,
       COUNT(loyalty_tier)          AS with_tier,
       COUNT(*) - COUNT(loyalty_tier) AS missing_tier,
       COUNT(DISTINCT loyalty_tier) AS distinct_tiers
FROM shop.customers;
