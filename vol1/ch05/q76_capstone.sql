-- Vol. 1, Chapter 5, Question 76 (capstone)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH seq AS (
  SELECT customer_id, order_id, order_total,
         ROW_NUMBER()     OVER w_desc AS recency,
         LAG(order_total) OVER w_asc  AS prev_total,
         SUM(order_total) OVER (
           PARTITION BY customer_id
           ORDER BY order_ts, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS running_spend,
         DENSE_RANK() OVER (PARTITION BY customer_id
                            ORDER BY order_total DESC)
           AS value_rank
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  WINDOW w_asc  AS (PARTITION BY customer_id
                    ORDER BY order_ts, order_id),
         w_desc AS (PARTITION BY customer_id
                    ORDER BY order_ts DESC, order_id DESC)
)
SELECT customer_id AS cust, order_id AS latest,
       order_total AS total, prev_total AS prev,
       order_total - prev_total AS change,
       running_spend AS lifetime, value_rank AS vrank
FROM seq
WHERE recency = 1
ORDER BY customer_id;
