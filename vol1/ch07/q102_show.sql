-- Vol. 1, Chapter 7, Question 102 (result)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT customer_sk AS sk, customer_id AS id,
       loyalty_tier AS tier, valid_from, valid_to
FROM shop.dim_customer
WHERE customer_id IN (102, 104, 109)
ORDER BY customer_sk;
