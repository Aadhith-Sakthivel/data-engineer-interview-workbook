-- Vol. 1, Chapter 5, Question 65 (rownum)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH ranked AS (
  SELECT order_id, ship_country, discount_amount,
         ROW_NUMBER() OVER (PARTITION BY ship_country
                            ORDER BY discount_amount DESC,
                                     order_id) AS rn
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT ship_country, order_id, discount_amount
FROM ranked
WHERE rn = 1
ORDER BY ship_country, order_id;
