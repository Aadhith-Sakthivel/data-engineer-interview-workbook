-- Vol. 1, Chapter 2, Question 17 (fix)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       COUNT(*) AS orders,
       COALESCE(SUM(discount_amount), 0) AS total_discount
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
