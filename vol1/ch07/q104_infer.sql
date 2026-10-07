-- Vol. 1, Chapter 7, Question 104 (insert inferred members)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
INSERT INTO shop.dim_customer
SELECT (SELECT MAX(customer_sk) FROM shop.dim_customer)
         + ROW_NUMBER() OVER (ORDER BY f.customer_id),
       f.customer_id, NULL, NULL,
       TIMESTAMP '1900-01-01 00:00:00',
       TIMESTAMP '9999-12-31 00:00:00', 'Y'
FROM (SELECT DISTINCT customer_id
      FROM shop.order_feed
      WHERE customer_id IS NOT NULL) f
WHERE NOT EXISTS (SELECT 1 FROM shop.dim_customer d
                  WHERE d.customer_id = f.customer_id);
