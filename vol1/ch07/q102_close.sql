-- Vol. 1, Chapter 7, Question 102 (SCD Type 2 step 1 (close))
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dim_customer d
USING shop.customer_snapshot s
ON  d.customer_id = s.customer_id
AND d.valid_to = TIMESTAMP '9999-12-31 00:00:00'
WHEN MATCHED
 AND d.loyalty_tier IS DISTINCT FROM s.loyalty_tier
  THEN UPDATE SET valid_to = TIMESTAMP '2026-04-02 00:00:00';
