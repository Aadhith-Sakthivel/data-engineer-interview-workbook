-- Vol. 1, Chapter 5, Question 65 (rank)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH ranked AS (
  SELECT order_id, ship_country, discount_amount,
         RANK() OVER (PARTITION BY ship_country
                      ORDER BY discount_amount DESC) AS rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT ship_country, order_id, discount_amount
FROM ranked
WHERE rnk = 1
ORDER BY ship_country, order_id;
