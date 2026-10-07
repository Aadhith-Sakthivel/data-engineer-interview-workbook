-- Vol. 1, Chapter 5, Question 74 (dedup)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH ranked AS (
  SELECT change_id, customer_id, loyalty_tier, changed_ts,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY changed_ts DESC,
                                     change_id DESC) AS rn
  FROM shop.customer_changes
)
SELECT customer_id, loyalty_tier, changed_ts, change_id
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
