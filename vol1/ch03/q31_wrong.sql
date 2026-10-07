-- Vol. 1, Chapter 3, Question 31 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT c.customer_id, COUNT(o.order_id) AS delivered
FROM shop.customers c
LEFT JOIN shop.orders o
  ON o.customer_id = c.customer_id
WHERE o.status = 'DELIVERED'
GROUP BY c.customer_id
ORDER BY c.customer_id;
