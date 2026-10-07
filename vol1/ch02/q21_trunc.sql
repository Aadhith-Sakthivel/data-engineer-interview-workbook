-- Vol. 1, Chapter 2, Question 21 (trunc)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT DATE_TRUNC('MONTH', order_ts) AS order_month,
       SUM(order_total)              AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY DATE_TRUNC('MONTH', order_ts)
ORDER BY order_month;
