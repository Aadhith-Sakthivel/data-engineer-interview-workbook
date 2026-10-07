-- Vol. 1, Chapter 4, Question 55 (broken)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: empty watermark => 0 rows (Q55).
SELECT COUNT(*) AS new_payments
FROM shop.payments p
WHERE p.paid_ts > (SELECT a.loaded_through
                   FROM shop.load_audit a
                   WHERE a.table_name = 'shop.payments');
