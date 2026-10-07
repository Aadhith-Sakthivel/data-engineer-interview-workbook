-- Vol. 1, Chapter 4, prose claim check, Question 45 (sum)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT SUM(order_total) AS total, COUNT(*) AS n,
       ROUND(AVG(order_total), 2) AS avg_total
FROM shop.orders;
