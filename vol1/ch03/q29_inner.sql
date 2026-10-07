-- Vol. 1, Chapter 3, Question 29 (inner)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*)      AS rows_joined,
       SUM(p.amount) AS amount_joined
FROM shop.payments p
JOIN shop.orders o
  ON o.order_id = p.order_id;
