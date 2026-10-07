-- Vol. 1, Chapter 6, Question 85 (countstar)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: COUNT(*) counts the spine row (Q85).
SELECT c.cal_date, COUNT(*) AS orders
FROM shop.calendar c
LEFT JOIN shop.orders o
  ON CAST(o.order_ts AS DATE) = c.cal_date
WHERE c.cal_date = DATE '2026-03-02'
GROUP BY c.cal_date;
