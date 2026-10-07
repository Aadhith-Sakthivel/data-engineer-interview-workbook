-- Vol. 1, Chapter 8, Question 117. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT order_id
FROM shop.order_facts
WHERE status = 'RETURNED' AND amount > 490;
