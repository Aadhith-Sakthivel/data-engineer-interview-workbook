-- Vol. 1, Chapter 3, Question 29 (all)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS payments, SUM(amount) AS amount
FROM shop.payments;
