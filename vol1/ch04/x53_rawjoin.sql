-- Vol. 1, Chapter 4, prose claim check, Question 53 (rawjoin)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH valid_orders AS (
  SELECT order_id, customer_id
  FROM shop.orders
  WHERE status <> 'CANCELLED'
)
SELECT v.customer_id, COUNT(*) AS orders
FROM valid_orders v
LEFT JOIN shop.payments p
  ON p.order_id = v.order_id
WHERE v.customer_id = 101
GROUP BY v.customer_id;
