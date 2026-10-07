-- Vol. 1, Chapter 8, Question 114. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT (SELECT COUNT(*) FROM shop.order_facts) AS fact_rows,
       (SELECT COUNT(*) FROM shop.daily_store_sales) AS summary_rows;
