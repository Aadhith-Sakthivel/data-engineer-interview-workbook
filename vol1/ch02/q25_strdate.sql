-- Vol. 1, Chapter 2, Question 25 (strdate)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT MAX(d) AS max_text,
       MAX(CAST(d AS DATE)) AS max_date
FROM (
  SELECT '2026-09-01' AS d UNION ALL
  SELECT '2026-10-01' UNION ALL
  SELECT '2026-9-15'
) t;
