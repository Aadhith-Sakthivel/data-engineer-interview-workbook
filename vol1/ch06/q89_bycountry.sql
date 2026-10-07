-- Vol. 1, Chapter 6, Question 89 (bycountry)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       COUNT(*) AS orders,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY order_total)
         AS median_total
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
ORDER BY ship_country;
