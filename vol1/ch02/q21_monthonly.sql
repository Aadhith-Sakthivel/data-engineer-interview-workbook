-- Vol. 1, Chapter 2, Question 21 (monthonly)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: merges the same month across years (Q21).
SELECT EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*) AS orders
FROM shop.orders
GROUP BY EXTRACT(MONTH FROM order_ts)
ORDER BY order_month;
