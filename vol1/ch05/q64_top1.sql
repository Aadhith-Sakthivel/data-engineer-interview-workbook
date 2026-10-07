-- Vol. 1, Chapter 5, Question 64 (top1)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH ranked AS (
  SELECT order_id, customer_id, order_total,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY order_total DESC,
                                     order_id) AS rn
  FROM shop.orders
)
SELECT customer_id, order_id, order_total
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
