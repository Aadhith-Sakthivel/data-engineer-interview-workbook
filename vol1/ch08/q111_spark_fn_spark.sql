-- Vol. 1, Chapter 8, Question 111. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT COUNT(*)
FROM shop.order_facts
WHERE MONTH(order_date) = 3;
