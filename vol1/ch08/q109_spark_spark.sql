-- Vol. 1, Chapter 8, Question 109. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'RETURNED';
