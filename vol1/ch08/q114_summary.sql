-- Vol. 1, Chapter 8, Question 114. Printed in the chapter.
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT s.region, SUM(d.revenue) AS revenue
FROM shop.daily_store_sales d
JOIN shop.stores s ON s.store_id = d.store_id
WHERE d.order_date >= DATE '2026-03-01'
  AND d.order_date <  DATE '2026-04-01'
GROUP BY s.region
ORDER BY s.region;
