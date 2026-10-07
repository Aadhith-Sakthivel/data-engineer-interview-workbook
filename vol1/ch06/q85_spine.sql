-- Vol. 1, Chapter 6, Question 85 (spine)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.cal_date,
       COUNT(o.order_id)                AS orders,
       COALESCE(SUM(o.order_total), 0.00) AS revenue
FROM shop.calendar c
LEFT JOIN shop.orders o
  ON CAST(o.order_ts AS DATE) = c.cal_date
WHERE c.cal_date BETWEEN DATE '2026-03-01'
                     AND DATE '2026-03-07'
GROUP BY c.cal_date
ORDER BY c.cal_date;
