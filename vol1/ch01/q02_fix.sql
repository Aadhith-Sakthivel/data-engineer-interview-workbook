-- Vol. 1, Chapter 1, Question 2 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, ship_country, status
FROM shop.orders
WHERE ship_country IN ('IN', 'SG')
  AND status = 'SHIPPED'
ORDER BY order_id;
