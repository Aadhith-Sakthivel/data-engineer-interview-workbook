-- Vol. 1, Chapter 8, Question 120. Printed in the chapter.
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region
ORDER BY s.region;
