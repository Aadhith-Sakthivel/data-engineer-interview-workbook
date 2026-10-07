-- Vol. 1, Chapter 8, Question 109. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'RETURNED';
