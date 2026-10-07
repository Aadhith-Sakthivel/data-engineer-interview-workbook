-- Vol. 1, Chapter 2, Question 23 (daily)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT CAST(order_ts AS DATE)       AS order_date,
       COUNT(DISTINCT customer_id)  AS daily_customers
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
GROUP BY CAST(order_ts AS DATE)
ORDER BY order_date;
