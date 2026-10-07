-- Vol. 1, Chapter 1, Question 10 (dq)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, status_code
FROM shop.legacy_status_feed
WHERE status_code IS NULL
   OR UPPER(TRIM(status_code)) NOT IN ('P', 'S', 'D', 'X')
ORDER BY order_id;
