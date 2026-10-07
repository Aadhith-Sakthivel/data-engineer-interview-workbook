-- Vol. 1, Chapter 8, Question 112. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
BEGIN;
DROP INDEX shop.ix_of_date;
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date = DATE '2026-03-15';
ROLLBACK;
