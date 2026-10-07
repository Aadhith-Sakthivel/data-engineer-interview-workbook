-- Vol. 1, Chapter 4, Question 55 (multi)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally fails: two audit rows for shop.orders (Q55).
SELECT COUNT(*) AS new_orders
FROM shop.orders o
WHERE o.order_ts > (SELECT a.loaded_through
                    FROM shop.load_audit a
                    WHERE a.table_name = 'shop.orders');
