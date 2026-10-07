-- Vol. 1, Chapter 4, Question 49 (in)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, customer_id
FROM shop.orders
WHERE customer_id IN (SELECT customer_id
                      FROM shop.customers
                      WHERE loyalty_tier = 'GOLD')
ORDER BY order_id;
