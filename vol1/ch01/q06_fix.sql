-- Vol. 1, Chapter 1, Question 6 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       ROUND(
         CAST(orders_cancelled AS DECIMAL(12,4))
           / NULLIF(orders_placed, 0),
         4) AS cancel_rate
FROM shop.daily_country_stats
ORDER BY ship_country;
