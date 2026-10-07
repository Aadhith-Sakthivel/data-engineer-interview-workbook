-- Vol. 1, Chapter 4, Question 55 (fix_payments)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS new_payments
FROM shop.payments p
WHERE p.paid_ts > COALESCE(
        (SELECT MAX(a.loaded_through)
         FROM shop.load_audit a
         WHERE a.table_name = 'shop.payments'),
        TIMESTAMP '1900-01-01 00:00:00');
