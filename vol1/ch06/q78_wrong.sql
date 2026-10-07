-- Vol. 1, Chapter 6, Question 78 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: WHERE removes the denominator (Q78).
SELECT COUNT(*) * 100.0 / COUNT(*) AS card_share
FROM shop.payments
WHERE method = 'CARD';
