-- Vol. 1, Chapter 1, Question 4 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, order_total, discount_amount,
       order_total - discount_amount AS net_amount
FROM shop.orders
WHERE ship_country = 'SG'
ORDER BY order_id;
