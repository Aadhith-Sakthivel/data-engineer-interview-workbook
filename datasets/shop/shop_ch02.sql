-- Shared dataset: shop (additional table used in Chapter 2)
-- Load after shop_ch01.sql. Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.

-- Daily order counts per country, produced by an upstream batch job
CREATE TABLE shop.daily_order_stats (
  stat_date         DATE,
  ship_country      VARCHAR(2),
  orders_placed     INT,
  orders_cancelled  INT
);

INSERT INTO shop.daily_order_stats VALUES
  (DATE '2026-04-01', 'IN', 1840, 37),
  (DATE '2026-04-02', 'IN',   20,  4),
  (DATE '2026-04-03', 'IN', 1900, 40),
  (DATE '2026-04-01', 'SG',  612,  9),
  (DATE '2026-04-02', 'SG',  590, 11),
  (DATE '2026-04-03', 'SG',   25,  5);
