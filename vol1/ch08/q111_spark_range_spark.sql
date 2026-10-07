-- Vol. 1, Chapter 8, Question 111. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
EXPLAIN FORMATTED
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-01'
  AND order_date <  DATE '2026-04-01';
