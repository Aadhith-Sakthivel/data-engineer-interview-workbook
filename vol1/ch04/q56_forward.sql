-- Vol. 1, Chapter 4, Question 56 (forward)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: CTE referenced before it is defined (Q56).
WITH a AS (SELECT x FROM b),
     b AS (SELECT 1 AS x)
SELECT x FROM a;
