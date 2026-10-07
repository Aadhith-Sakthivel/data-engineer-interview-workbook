-- Vol. 1, Chapter 8, Question 111. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-15'
  AND order_date <  DATE '2026-03-16';
