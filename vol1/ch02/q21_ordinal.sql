-- Vol. 1, Chapter 2, Question 21 (ordinal)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*) AS orders
FROM shop.orders
GROUP BY 1
ORDER BY 1;
