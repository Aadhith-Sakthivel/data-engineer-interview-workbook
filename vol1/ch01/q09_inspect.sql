-- Vol. 1, Chapter 1, Question 9 (inspect)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT customer_id,
       middle_name,
       middle_name IS NULL AS is_null,
       LENGTH(middle_name) AS len
FROM shop.customer_names_stg
ORDER BY customer_id;
