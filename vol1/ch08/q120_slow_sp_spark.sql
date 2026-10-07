-- Vol. 1, Chapter 8, Question 120. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region;
