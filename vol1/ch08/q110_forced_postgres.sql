-- Vol. 1, Chapter 8, Question 110. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
SET enable_seqscan = off;
EXPLAIN
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'DELIVERED';
