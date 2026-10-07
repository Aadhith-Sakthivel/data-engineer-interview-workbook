-- Vol. 1, Chapter 8, Question 114. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status <> 'CANCELLED'
  AND f.order_date >= DATE '2026-03-01'
  AND f.order_date <  DATE '2026-04-01'
GROUP BY s.region
ORDER BY s.region;
