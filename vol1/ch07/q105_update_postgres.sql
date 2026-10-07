-- Vol. 1, Chapter 7, Question 105 (UPDATE ... NOT EXISTS)
-- Dialect: PostgreSQL only; Delta Lake rejects subqueries in UPDATE.
UPDATE shop.dw_orders t
SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00'
WHERE t.deleted_ts IS NULL
  AND NOT EXISTS (SELECT 1 FROM shop.orders s
                  WHERE s.order_id = t.order_id);
