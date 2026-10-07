-- Vol. 1, Chapter 8, Question 111. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n
FROM shop.order_facts
WHERE EXTRACT(YEAR  FROM order_date) = 2026
  AND EXTRACT(MONTH FROM order_date) = 3
  AND EXTRACT(DAY   FROM order_date) = 15;
