-- Vol. 1, Chapter 8, Question 111. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE EXTRACT(YEAR  FROM order_date) = 2026
  AND EXTRACT(MONTH FROM order_date) = 3
  AND EXTRACT(DAY   FROM order_date) = 15;
