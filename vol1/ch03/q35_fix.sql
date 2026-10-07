-- Vol. 1, Chapter 3, Question 35 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH paid AS (
  SELECT order_id, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY order_id
),
units AS (
  SELECT order_id, SUM(quantity) AS units
  FROM shop.order_items
  GROUP BY order_id
)
SELECT o.order_id, pd.paid, u.units
FROM shop.orders o
LEFT JOIN paid  pd ON pd.order_id = o.order_id
LEFT JOIN units u  ON u.order_id  = o.order_id
WHERE o.order_id IN (5001, 5005, 5008, 5011)
ORDER BY o.order_id;
