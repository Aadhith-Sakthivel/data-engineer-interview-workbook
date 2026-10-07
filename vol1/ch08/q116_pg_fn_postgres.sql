-- Vol. 1, Chapter 8, Question 116. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE EXTRACT(MONTH FROM order_month) = 3;
