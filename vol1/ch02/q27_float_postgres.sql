-- Vol. 1, Chapter 2, Question 27 (float, postgres syntax)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT SUM(x) AS s FROM (SELECT CAST(0.1 AS DOUBLE PRECISION) AS x UNION ALL SELECT CAST(0.2 AS DOUBLE PRECISION) UNION ALL SELECT CAST(0.3 AS DOUBLE PRECISION)) t;
