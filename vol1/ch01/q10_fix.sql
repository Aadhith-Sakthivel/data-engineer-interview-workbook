-- Vol. 1, Chapter 1, Question 10 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, status_code,
       CASE UPPER(TRIM(status_code))
         WHEN 'P' THEN 'PLACED'
         WHEN 'S' THEN 'SHIPPED'
         WHEN 'D' THEN 'DELIVERED'
         WHEN 'X' THEN 'CANCELLED'
         ELSE 'UNMAPPED'
       END AS status
FROM shop.legacy_status_feed
ORDER BY order_id;
