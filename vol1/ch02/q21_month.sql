-- Vol. 1, Chapter 2, Question 21 (month)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT EXTRACT(YEAR FROM order_ts)  AS order_year,
       EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*)                     AS orders,
       SUM(order_total)             AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY EXTRACT(YEAR FROM order_ts),
         EXTRACT(MONTH FROM order_ts)
ORDER BY order_year, order_month;
