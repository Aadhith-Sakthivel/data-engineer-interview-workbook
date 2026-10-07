-- Vol. 1, Chapter 7, Question 104 (resolve inferred member)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dim_customer d
USING (SELECT 110 AS customer_id,
              'm.haddad@example.com' AS email,
              'BRONZE' AS loyalty_tier) s
ON d.customer_id = s.customer_id AND d.inferred = 'Y'
WHEN MATCHED THEN
  UPDATE SET email        = s.email,
             loyalty_tier = s.loyalty_tier,
             inferred     = 'N';
