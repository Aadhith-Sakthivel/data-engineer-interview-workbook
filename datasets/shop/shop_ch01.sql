-- Shared dataset: shop (tables used in Chapter 1)
-- Portable: runs unchanged on PostgreSQL 16 and Spark SQL 3.5 / 4.0.
-- All names, emails and values are synthetic. example.com is a reserved domain.

CREATE SCHEMA IF NOT EXISTS shop;

CREATE TABLE shop.customers (
  customer_id   INT,
  full_name     VARCHAR(100),
  email         VARCHAR(200),
  country_code  VARCHAR(2),
  signup_date   DATE,
  loyalty_tier  VARCHAR(10)
);

INSERT INTO shop.customers VALUES
  (101, 'Asha Menon',    'asha.m@example.com',   'IN', DATE '2024-01-15', 'GOLD'),
  (102, 'Daniel Okafor', 'd.okafor@example.com', 'SG', DATE '2024-03-02', 'SILVER'),
  (103, 'Mei Lin Tan',   NULL,                   'SG', DATE '2024-06-20', NULL),
  (104, 'Rahul Verma',   'rahul.v@example.com',  'IN', DATE '2025-02-11', NULL),
  (105, 'Sofia Ruiz',    'sofia.r@example.com',  'GB', DATE '2025-05-30', 'GOLD'),
  (106, 'Kenji Sato',    'k.sato@example.com',   'IN', DATE '2025-09-08', 'BRONZE'),
  (108, 'Lucas Moreau',  'l.moreau@example.com', 'GB', DATE '2026-01-19', 'SILVER');

CREATE TABLE shop.orders (
  order_id         INT,
  customer_id      INT,
  order_ts         TIMESTAMP,
  status           VARCHAR(12),
  order_total      DECIMAL(10,2),
  discount_amount  DECIMAL(10,2),
  ship_country     VARCHAR(2),
  promo_code       VARCHAR(20)
);

INSERT INTO shop.orders VALUES
  (5001, 101, TIMESTAMP '2026-03-01 09:15:00', 'DELIVERED', 2400.00, 200.00, 'IN', 'SPRING_10'),
  (5002, 102, TIMESTAMP '2026-03-03 14:40:00', 'SHIPPED',    180.50,   NULL, 'SG', NULL),
  (5003, 104, TIMESTAMP '2026-03-05 11:05:00', 'SHIPPED',     75.00,   0.00, 'IN', NULL),
  (5004, 103, TIMESTAMP '2026-03-08 19:22:00', 'CANCELLED',  560.00,   NULL, 'SG', NULL),
  (5005, 105, TIMESTAMP '2026-03-12 08:00:00', 'DELIVERED', 1320.00, 120.00, 'GB', 'VIP20'),
  (5006, 101, TIMESTAMP '2026-03-15 16:30:00', 'PLACED',      95.00,   NULL, 'IN', NULL),
  (5007, 106, TIMESTAMP '2026-03-20 10:10:00', 'SHIPPED',    430.00,  43.00, 'IN', 'SPRING10'),
  (5008, 102, TIMESTAMP '2026-03-25 21:45:00', 'DELIVERED',  999.99,  50.00, 'SG', 'SPRING_10'),
  (5009, 108, TIMESTAMP '2026-03-31 18:30:00', 'PLACED',     260.00,   NULL, 'GB', NULL),
  (5010, 104, TIMESTAMP '2026-04-02 07:55:00', 'CANCELLED',   45.00,   NULL, 'IN', NULL),
  (5011, 105, TIMESTAMP '2026-04-06 13:20:00', 'SHIPPED',    610.00, 120.00, 'GB', 'VIP20'),
  (5012, 106, TIMESTAMP '2026-04-09 12:00:00', 'DELIVERED',  150.00,   NULL, 'AE', NULL);

-- A daily aggregate produced by an upstream batch job
CREATE TABLE shop.daily_country_stats (
  stat_date         DATE,
  ship_country      VARCHAR(2),
  orders_placed     INT,
  orders_cancelled  INT
);

INSERT INTO shop.daily_country_stats VALUES
  (DATE '2026-04-01', 'IN', 1840, 37),
  (DATE '2026-04-01', 'SG',  612,  9),
  (DATE '2026-04-01', 'GB',  455, 12),
  (DATE '2026-04-01', 'AE',    0,  0);

-- Staging copy of a customer extract migrated from a legacy database
CREATE TABLE shop.customer_names_stg (
  customer_id  INT,
  first_name   VARCHAR(50),
  middle_name  VARCHAR(50),
  last_name    VARCHAR(50)
);

INSERT INTO shop.customer_names_stg VALUES
  (201, 'Arjun',  'K',   'Iyer'),
  (202, 'Grace',  NULL,  'Lim'),
  (203, 'Tomas',  '',    'Novak'),
  (204, 'Leela',  NULL,  'Das'),
  (205, 'Omar',   '  ',  'Haddad'),
  (206, 'Hana',   'Mae', 'Kato');

-- Status feed from a legacy order system (single-letter codes)
CREATE TABLE shop.legacy_status_feed (
  order_id     INT,
  status_code  VARCHAR(2)
);

INSERT INTO shop.legacy_status_feed VALUES
  (9001, 'P'), (9002, 'S'), (9003, 'D'), (9004, 'X'),
  (9005, 'S'), (9006, 'R'), (9007, 's'), (9008, NULL);
