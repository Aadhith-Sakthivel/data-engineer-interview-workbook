-- Vol. 1, Chapter 8, Question 110. Printed in the chapter.
-- Dialect: PostgreSQL 16 only.
EXPLAIN
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'DELIVERED';
