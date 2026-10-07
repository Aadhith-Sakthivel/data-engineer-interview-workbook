-- Vol. 1, Chapter 8, Question 119. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT COUNT(*)
FROM shop.order_facts_s
WHERE order_date >= DATE '2026-04-01';
