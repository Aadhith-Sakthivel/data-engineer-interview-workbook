-- Vol. 1, Chapter 3, Question 29 (left)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COALESCE(o.ship_country, 'UNALLOCATED') AS country,
       SUM(p.amount) AS cash_received
FROM shop.payments p
LEFT JOIN shop.orders o
  ON o.order_id = p.order_id
GROUP BY COALESCE(o.ship_country, 'UNALLOCATED')
ORDER BY country;
