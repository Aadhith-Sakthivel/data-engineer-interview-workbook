-- Vol. 1, Chapter 2, Question 27 (decimal)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT SUM(x) AS s
FROM (
  SELECT CAST(0.1 AS DECIMAL(10,2)) AS x UNION ALL
  SELECT CAST(0.2 AS DECIMAL(10,2)) UNION ALL
  SELECT CAST(0.3 AS DECIMAL(10,2))
) t;
