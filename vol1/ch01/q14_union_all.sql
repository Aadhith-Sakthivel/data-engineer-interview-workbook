-- Vol. 1, Chapter 1, Question 14 (union_all)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT ship_country FROM shop.orders WHERE status = 'SHIPPED'
UNION ALL
SELECT ship_country FROM shop.orders WHERE status = 'CANCELLED'
ORDER BY ship_country;
