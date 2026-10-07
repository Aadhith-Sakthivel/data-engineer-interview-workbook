-- Vol. 1, Chapter 1, Question 9 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT customer_id,
       NULLIF(TRIM(middle_name), '') AS middle_name
FROM shop.customer_names_stg
ORDER BY customer_id;
