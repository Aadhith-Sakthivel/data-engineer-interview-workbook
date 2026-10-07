-- Vol. 1, Chapter 3, Question 41 (right)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n
FROM shop.payments p
RIGHT JOIN shop.orders o
  ON o.order_id = p.order_id;
