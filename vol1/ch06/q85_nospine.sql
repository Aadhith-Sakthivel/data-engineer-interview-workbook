-- Vol. 1, Chapter 6, Question 85 (nospine)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Missing days are absent without a spine (Q85).
SELECT CAST(order_ts AS DATE) AS order_date, COUNT(*) AS orders
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-03-08 00:00:00'
GROUP BY CAST(order_ts AS DATE)
ORDER BY order_date;
