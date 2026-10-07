-- Vol. 1, Chapter 1, Question 3 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT customer_id, loyalty_tier
FROM shop.customers
WHERE loyalty_tier <> 'GOLD'
ORDER BY customer_id;
