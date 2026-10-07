-- Vol. 1, Chapter 2, Question 20 (wrong)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT ship_country,
       ROUND(AVG(CAST(orders_cancelled AS DECIMAL(12,4))
                 / NULLIF(orders_placed, 0)), 4) AS avg_daily_rate
FROM shop.daily_order_stats
GROUP BY ship_country
ORDER BY ship_country;
