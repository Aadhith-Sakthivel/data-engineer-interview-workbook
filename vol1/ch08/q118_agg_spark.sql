-- Vol. 1, Chapter 8, Question 118. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT store_id, COUNT(*) AS orders
FROM shop.order_facts
GROUP BY store_id;
