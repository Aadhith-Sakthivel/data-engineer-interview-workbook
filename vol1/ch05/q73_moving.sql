-- Vol. 1, Chapter 5, Question 73 (moving)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country AS ctry, stat_date, orders_placed,
       ROUND(AVG(orders_placed) OVER (
         PARTITION BY ship_country
         ORDER BY stat_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1)
         AS avg_3_rows,
       COUNT(*) OVER (
         PARTITION BY ship_country
         ORDER BY stat_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
         AS rows_used
FROM shop.daily_order_stats
ORDER BY ship_country, stat_date;
