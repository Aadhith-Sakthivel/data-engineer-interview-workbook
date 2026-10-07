-- Vol. 1, Chapter 8, Question 115. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
