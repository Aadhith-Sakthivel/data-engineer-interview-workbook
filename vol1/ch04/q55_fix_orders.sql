-- Vol. 1, Chapter 4, Question 55 (fix_orders)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT o.order_id, o.order_ts
FROM shop.orders o
WHERE o.order_ts > (SELECT MAX(a.loaded_through)
                    FROM shop.load_audit a
                    WHERE a.table_name = 'shop.orders')
ORDER BY o.order_id;
