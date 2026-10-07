-- Vol. 1, Chapter 5, Question 62 (nullpart)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT payment_id,
       COUNT(*) OVER (PARTITION BY order_id) AS n
FROM shop.payments
WHERE payment_id IN (7008, 7009)
ORDER BY payment_id;
