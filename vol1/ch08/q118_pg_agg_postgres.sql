-- Vol. 1, Chapter 8, Question 118. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT store_id, COUNT(*) AS orders
FROM shop.order_facts
GROUP BY store_id;
