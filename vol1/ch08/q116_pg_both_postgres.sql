-- Vol. 1, Chapter 8, Question 116. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
