-- Vol. 1, Chapter 8, Question 120. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND f.order_month = DATE '2026-04-01'
GROUP BY s.region;
