-- Vol. 1, Chapter 2, Question 28 (nulls_multi)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Spark SQL only: PostgreSQL has no multi-argument COUNT(DISTINCT).
SELECT COUNT(DISTINCT customer_id, promo_code) AS pairs
FROM shop.orders;
