-- Vol. 1, Chapter 7, Question 104 (result)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT customer_sk AS sk, email, loyalty_tier AS tier,
       inferred
FROM shop.dim_customer
WHERE customer_id = 110;
