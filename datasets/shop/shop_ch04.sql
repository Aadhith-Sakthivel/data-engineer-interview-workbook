-- Shared dataset: shop (table added in Chapter 4)
-- Load after shop_ch01.sql .. shop_ch03.sql.
-- Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.

-- Load audit: one row per completed load of a table.
-- loaded_through = the high-water mark of that load.
-- No row exists yet for shop.payments (never loaded).
CREATE TABLE shop.load_audit (
  table_name      VARCHAR(40),
  loaded_through  TIMESTAMP
);

INSERT INTO shop.load_audit VALUES
  ('shop.orders', TIMESTAMP '2026-03-15 00:00:00'),
  ('shop.orders', TIMESTAMP '2026-04-01 00:00:00');
