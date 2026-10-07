-- Vol. 1, Chapter 2, Question 19 (count_else0)
-- Dialect: ANSI SQL unless noted. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: counts every row (discussed in Q19).
SELECT COUNT(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS wrong_cancelled
FROM shop.orders;
