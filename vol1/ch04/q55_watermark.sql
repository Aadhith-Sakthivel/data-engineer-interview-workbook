-- Vol. 1, Chapter 4, Question 55 (watermark)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT MAX(a.loaded_through) AS watermark
FROM shop.load_audit a
WHERE a.table_name = 'shop.payments';
