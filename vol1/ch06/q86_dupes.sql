-- Vol. 1, Chapter 6, Question 86 (dupes)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country, stat_date, COUNT(*) AS n
FROM shop.daily_order_stats
GROUP BY ship_country, stat_date
HAVING COUNT(*) > 1;
