-- Vol. 1, Chapter 5, Question 70 (removed)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH lvl AS (
  SELECT change_id, customer_id, loyalty_tier,
         changed_ts,
         CASE loyalty_tier
           WHEN 'BRONZE' THEN 1
           WHEN 'SILVER' THEN 2
           WHEN 'GOLD'   THEN 3
           ELSE 0
         END AS tier_level
  FROM shop.customer_changes
),
seq AS (
  SELECT change_id, customer_id, tier_level,
         LAG(tier_level) OVER (PARTITION BY customer_id
                               ORDER BY changed_ts, change_id)
           AS prev_level
  FROM lvl
)
SELECT customer_id, change_id
FROM seq
WHERE tier_level < prev_level
ORDER BY customer_id, change_id;
