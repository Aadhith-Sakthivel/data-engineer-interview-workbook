-- Vol. 1, Chapter 3, Question 32 (leftnull)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT o.order_id, o.status
FROM shop.orders o
LEFT JOIN shop.payments p
  ON p.order_id = o.order_id
WHERE p.payment_id IS NULL
ORDER BY o.order_id;
