-- Vol. 1, Chapter 8, Question 112. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT order_id, order_date
FROM shop.order_facts
WHERE customer_id = 42
  AND order_date >= DATE '2026-02-15'
ORDER BY order_date;
