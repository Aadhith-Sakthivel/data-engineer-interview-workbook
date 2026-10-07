-- Vol. 1, Chapter 1, Question 5 (wrong)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect version discussed in the book.
SELECT order_id, order_total,
       CASE
         WHEN order_total >= 100  THEN 'MEDIUM'
         WHEN order_total >= 1000 THEN 'LARGE'
         ELSE 'SMALL'
       END AS size_band
FROM shop.orders
WHERE order_id IN (5001, 5003, 5005, 5009)
ORDER BY order_id;
