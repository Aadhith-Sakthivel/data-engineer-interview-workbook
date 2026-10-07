-- Vol. 1, Chapter 7, Question 107 (audit rows)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT table_name, loaded_through
FROM shop.load_audit
ORDER BY loaded_through;
