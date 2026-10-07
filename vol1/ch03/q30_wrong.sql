-- Vol. 1, Chapter 3, Question 30 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT COUNT(*) AS gold_customers
FROM shop.customers c
JOIN shop.orders o
  ON o.customer_id = c.customer_id
WHERE c.loyalty_tier = 'GOLD';
