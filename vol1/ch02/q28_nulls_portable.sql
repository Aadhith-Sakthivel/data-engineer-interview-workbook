-- Vol. 1, Chapter 2, Question 28 (nulls_portable)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS pairs
FROM (
  SELECT DISTINCT customer_id, promo_code
  FROM shop.orders
) p;
