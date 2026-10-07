-- Vol. 1, Chapter 5, Question 66 (rank3)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Returns no rows: RANK skips 3 after a tie (Q66).
WITH ranked AS (
  SELECT order_id, discount_amount,
         RANK() OVER (ORDER BY discount_amount DESC) AS rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT order_id, discount_amount
FROM ranked
WHERE rnk = 3;
