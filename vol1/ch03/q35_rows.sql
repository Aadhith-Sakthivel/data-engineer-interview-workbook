-- Vol. 1, Chapter 3, Question 35 (rows)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT o.order_id, COUNT(*) AS joined_rows
FROM shop.orders o
JOIN shop.payments p    ON p.order_id = o.order_id
JOIN shop.order_items i ON i.order_id = o.order_id
GROUP BY o.order_id
ORDER BY o.order_id;
