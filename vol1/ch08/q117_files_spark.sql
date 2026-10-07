-- Vol. 1, Chapter 8, Question 117. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
SELECT COUNT(DISTINCT _metadata.file_path) AS files,
       COUNT(*) AS n FROM shop.order_facts;
