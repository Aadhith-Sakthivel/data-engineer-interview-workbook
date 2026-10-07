-- Vol. 1, Chapter 8, Question 117. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
SELECT _metadata.file_path AS f, MIN(order_date) AS mn, MAX(order_date) AS mx, COUNT(*) AS n
FROM shop.order_facts GROUP BY _metadata.file_path;
