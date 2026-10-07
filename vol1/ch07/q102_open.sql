-- Vol. 1, Chapter 7, Question 102 (SCD Type 2 step 2 (open))
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
INSERT INTO shop.dim_customer
SELECT (SELECT MAX(customer_sk) FROM shop.dim_customer)
         + ROW_NUMBER() OVER (ORDER BY s.customer_id),
       s.customer_id, s.email, s.loyalty_tier,
       TIMESTAMP '2026-04-02 00:00:00',
       TIMESTAMP '9999-12-31 00:00:00', 'N'
FROM shop.customer_snapshot s
WHERE NOT EXISTS (
  SELECT 1 FROM shop.dim_customer d
  WHERE d.customer_id = s.customer_id
    AND d.valid_to = TIMESTAMP '9999-12-31 00:00:00');
