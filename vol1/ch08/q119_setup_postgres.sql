-- Vol. 1, Chapter 8, Question 119. Evidence query (not printed).
-- Dialect: PostgreSQL 16 only.
CREATE TABLE shop.order_facts_s
  WITH (autovacuum_enabled = false) AS
SELECT * FROM shop.order_facts
WHERE order_date < DATE '2026-04-01';
ANALYZE shop.order_facts_s;
INSERT INTO shop.order_facts_s
SELECT * FROM shop.order_facts
WHERE order_date >= DATE '2026-04-01';
