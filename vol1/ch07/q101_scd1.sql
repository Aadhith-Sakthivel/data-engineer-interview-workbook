-- Vol. 1, Chapter 7, Question 101 (SCD Type 1)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dim_customer d
USING shop.customer_snapshot s
ON d.customer_id = s.customer_id
WHEN MATCHED AND d.email IS DISTINCT FROM s.email
  THEN UPDATE SET email = s.email;
