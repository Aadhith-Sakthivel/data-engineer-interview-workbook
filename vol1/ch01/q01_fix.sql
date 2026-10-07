-- Vol. 1, Chapter 1, Question 1 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id,
       order_total - COALESCE(discount_amount, 0) AS net_amount
FROM shop.orders
WHERE order_total - COALESCE(discount_amount, 0) > 500
ORDER BY net_amount DESC;
