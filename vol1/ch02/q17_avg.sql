-- Vol. 1, Chapter 2, Question 17 (avg)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ROUND(AVG(discount_amount), 2) AS avg_recorded,
       ROUND(SUM(discount_amount) / COUNT(*), 2)
         AS avg_all_orders,
       COUNT(discount_amount) AS with_value
FROM shop.orders;
