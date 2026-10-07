-- Vol. 1, Chapter 2, Question 23 (sum_daily)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: sums a non-additive measure (Q23).
SELECT SUM(daily_customers) AS summed_daily
FROM (
  SELECT CAST(order_ts AS DATE)      AS order_date,
         COUNT(DISTINCT customer_id) AS daily_customers
  FROM shop.orders
  WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
    AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
  GROUP BY CAST(order_ts AS DATE)
) d;
