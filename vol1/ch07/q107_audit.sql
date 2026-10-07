-- Vol. 1, Chapter 7, Question 107 (idempotent watermark write)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
INSERT INTO shop.load_audit (table_name, loaded_through)
SELECT 'shop.orders', TIMESTAMP '2026-04-10 00:00:00'
WHERE NOT EXISTS (
  SELECT 1 FROM shop.load_audit
  WHERE table_name = 'shop.orders'
    AND loaded_through >= TIMESTAMP '2026-04-10 00:00:00');
