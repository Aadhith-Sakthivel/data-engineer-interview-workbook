-- Vol. 1, Chapter 5, Question 74 (check)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH latest AS (
  SELECT customer_id, loyalty_tier,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY changed_ts DESC,
                                     change_id DESC) AS rn
  FROM shop.customer_changes
)
SELECT COUNT(*) AS mismatches
FROM latest l
JOIN shop.customers c
  ON c.customer_id = l.customer_id
WHERE l.rn = 1
  AND l.loyalty_tier IS DISTINCT FROM c.loyalty_tier;
