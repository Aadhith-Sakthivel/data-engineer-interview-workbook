-- Vol. 1, Chapter 7, Question 103 (effective-dated lookup. Continues from Question 102.)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT o.order_id, o.customer_id AS cust, o.order_ts,
       COALESCE(d.customer_sk, -1) AS sk,
       d.loyalty_tier AS tier
FROM shop.orders o
LEFT JOIN shop.dim_customer d
  ON  d.customer_id = o.customer_id
  AND o.order_ts >= d.valid_from
  AND o.order_ts <  d.valid_to
WHERE o.customer_id IN (102, 104)
ORDER BY o.order_id;
