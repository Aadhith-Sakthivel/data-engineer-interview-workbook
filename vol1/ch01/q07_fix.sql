-- Vol. 1, Chapter 1, Question 7 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, discount_amount
FROM shop.orders
ORDER BY discount_amount DESC NULLS LAST, order_id
LIMIT 2;
