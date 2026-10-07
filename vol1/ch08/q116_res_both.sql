-- Vol. 1, Chapter 8, Question 116. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT SUM(amount) AS s
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
