-- Vol. 1, Chapter 1, Question 12 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, order_ts
FROM shop.orders
WHERE order_ts BETWEEN '2026-03-01' AND '2026-03-31'
ORDER BY order_id;
