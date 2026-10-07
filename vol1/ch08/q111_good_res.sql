-- Vol. 1, Chapter 8, Question 111. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-15'
  AND order_date <  DATE '2026-03-16';
