-- Vol. 1, Chapter 5, Question 66 (dense3)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH ranked AS (
  SELECT order_id, discount_amount,
         DENSE_RANK() OVER (ORDER BY discount_amount DESC)
           AS dense_rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT order_id, discount_amount
FROM ranked
WHERE dense_rnk = 3;
