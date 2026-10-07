-- Vol. 1, Chapter 2, Question 20 (fix)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       SUM(orders_cancelled) AS cancelled,
       SUM(orders_placed)    AS placed,
       ROUND(CAST(SUM(orders_cancelled) AS DECIMAL(12,4))
             / NULLIF(SUM(orders_placed), 0), 4) AS cancel_rate
FROM shop.daily_order_stats
GROUP BY ship_country
ORDER BY ship_country;
