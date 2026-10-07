-- Vol. 1, Chapter 1, Question 13 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, promo_code
FROM shop.orders
WHERE promo_code LIKE '%!_%' ESCAPE '!'
ORDER BY order_id;
