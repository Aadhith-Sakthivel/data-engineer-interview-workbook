-- Vol. 1, Chapter 4, Question 56 (chain)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH b AS (SELECT 1 AS x),
     a AS (SELECT x + 1 AS y FROM b)
SELECT a.y, b.x FROM a CROSS JOIN b;
