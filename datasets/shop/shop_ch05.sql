-- Shared dataset: shop (table added in Chapter 5)
-- Load after shop_ch01.sql .. shop_ch04.sql.
-- Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.

-- Change feed (CDC-style) for customer loyalty tiers.
-- Grain: one row per change event (change_id).
-- Several events per customer; 105 has two events in the
-- same second; 106's last event was delivered twice.
-- The latest event per customer matches shop.customers.
CREATE TABLE shop.customer_changes (
  change_id     INT,
  customer_id   INT,
  loyalty_tier  VARCHAR(10),
  changed_ts    TIMESTAMP,
  op            VARCHAR(1)
);

INSERT INTO shop.customer_changes VALUES
  ( 1, 101, 'SILVER', TIMESTAMP '2024-01-15 10:00:00', 'I'),
  ( 2, 101, 'GOLD',   TIMESTAMP '2025-06-01 09:00:00', 'U'),
  ( 3, 102, 'SILVER', TIMESTAMP '2024-03-02 11:00:00', 'I'),
  ( 4, 104, 'BRONZE', TIMESTAMP '2025-02-11 12:00:00', 'I'),
  ( 5, 104, NULL,     TIMESTAMP '2025-11-20 08:00:00', 'U'),
  ( 6, 105, 'SILVER', TIMESTAMP '2025-05-30 10:00:00', 'I'),
  ( 7, 105, 'SILVER', TIMESTAMP '2026-01-10 09:30:00', 'U'),
  ( 8, 105, 'GOLD',   TIMESTAMP '2026-01-10 09:30:00', 'U'),
  ( 9, 106, 'SILVER', TIMESTAMP '2025-09-08 14:00:00', 'I'),
  (10, 106, 'BRONZE', TIMESTAMP '2026-02-01 09:00:00', 'U'),
  (11, 106, 'BRONZE', TIMESTAMP '2026-02-01 09:00:00', 'U'),
  (12, 108, 'SILVER', TIMESTAMP '2026-01-19 16:00:00', 'I');
