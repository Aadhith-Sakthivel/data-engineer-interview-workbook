-- Vol. 1, Chapter 2, Question 19 (case)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country,
       COUNT(*) AS total,
       SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END)
         AS delivered,
       SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS cancelled,
       SUM(CASE WHEN status = 'CANCELLED'
                THEN order_total ELSE 0 END) AS cancelled_value
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
