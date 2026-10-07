-- Shared dataset: shop, Chapter 18 (data modeling).
-- Load after shop_ch01.sql .. shop_ch06.sql. Creates schema mart:
-- a small star schema built from the shop tables. All values are
-- synthetic. Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.
-- Validity ranges are half-open: valid_from <= t < valid_to;
-- 9999-12-31 marks the current version. Key -1 = unknown member.

CREATE SCHEMA IF NOT EXISTS mart;

-- Date dimension. Grain: one row per calendar day.
CREATE TABLE mart.dim_date AS
SELECT CAST(EXTRACT(YEAR FROM cal_date) * 10000
            + EXTRACT(MONTH FROM cal_date) * 100
            + EXTRACT(DAY FROM cal_date) AS INT) AS date_key,
       cal_date,
       month_start
FROM shop.calendar;

-- Customer dimension, Type 2 on loyalty_tier. Mirrors Chapter 7's
-- shop.dim_customer, plus country, an unknown member (-1) and one
-- later change: customer 102 moved to GOLD on 2026-04-01.
-- Grain: one row per customer version.
CREATE TABLE mart.dim_customer (
  customer_sk   INT,
  customer_id   INT,
  country_code  VARCHAR(7),
  loyalty_tier  VARCHAR(10),
  valid_from    TIMESTAMP,
  valid_to      TIMESTAMP,
  is_current    VARCHAR(1)
);

INSERT INTO mart.dim_customer VALUES
  (-1,  -1, 'UNKNOWN', 'UNKNOWN',
        TIMESTAMP '1900-01-01 00:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  ( 1, 101, 'IN', 'SILVER',
        TIMESTAMP '2024-01-15 10:00:00',
        TIMESTAMP '2025-06-01 09:00:00', 'N'),
  ( 2, 101, 'IN', 'GOLD',
        TIMESTAMP '2025-06-01 09:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  ( 3, 102, 'SG', 'SILVER',
        TIMESTAMP '2024-03-02 11:00:00',
        TIMESTAMP '2026-04-01 00:00:00', 'N'),
  ( 4, 103, 'SG', NULL,
        TIMESTAMP '2024-06-20 00:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  ( 5, 104, 'IN', 'BRONZE',
        TIMESTAMP '2025-02-11 12:00:00',
        TIMESTAMP '2025-11-20 08:00:00', 'N'),
  ( 6, 104, 'IN', NULL,
        TIMESTAMP '2025-11-20 08:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  ( 7, 105, 'GB', 'SILVER',
        TIMESTAMP '2025-05-30 10:00:00',
        TIMESTAMP '2026-01-10 09:30:00', 'N'),
  ( 8, 105, 'GB', 'GOLD',
        TIMESTAMP '2026-01-10 09:30:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  ( 9, 106, 'IN', 'SILVER',
        TIMESTAMP '2025-09-08 14:00:00',
        TIMESTAMP '2026-02-01 09:00:00', 'N'),
  (10, 106, 'IN', 'BRONZE',
        TIMESTAMP '2026-02-01 09:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  (11, 108, 'GB', 'SILVER',
        TIMESTAMP '2026-01-19 16:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y'),
  (12, 102, 'SG', 'GOLD',
        TIMESTAMP '2026-04-01 00:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'Y');

-- Product dimension, Type 2 on category (P4 moved to DISPLAYS
-- on 2026-04-01). Grain: one row per product version.
CREATE TABLE mart.dim_product (
  product_sk    INT,
  product_id    VARCHAR(7),
  product_name  VARCHAR(20),
  category      VARCHAR(12),
  valid_from    DATE,
  valid_to      DATE,
  is_current    VARCHAR(1)
);

INSERT INTO mart.dim_product VALUES
  (-1, 'UNKNOWN', 'Unknown',    'UNKNOWN',
        DATE '1900-01-01', DATE '9999-12-31', 'Y'),
  ( 1, 'P1', 'Laptop',     'COMPUTING',
        DATE '2026-01-01', DATE '9999-12-31', 'Y'),
  ( 2, 'P2', 'Mouse',      'ACCESSORIES',
        DATE '2026-01-01', DATE '9999-12-31', 'Y'),
  ( 3, 'P3', 'Headphones', 'AUDIO',
        DATE '2026-01-01', DATE '9999-12-31', 'Y'),
  ( 4, 'P4', 'Monitor',    'COMPUTING',
        DATE '2026-01-01', DATE '2026-04-01', 'N'),
  ( 5, 'P5', 'Keyboard',   'ACCESSORIES',
        DATE '2026-01-01', DATE '9999-12-31', 'Y'),
  ( 6, 'P4', 'Monitor',    'DISPLAYS',
        DATE '2026-04-01', DATE '9999-12-31', 'Y');

-- Transaction fact. Grain: one row per order line.
-- order_id is a degenerate dimension. customer_sk and product_sk
-- point at the versions valid at order time. line_amount =
-- quantity x list price on the order date (for P5 on 2026-03-25,
-- whose price rows overlap, the later version, 55.00, was used).
CREATE TABLE mart.fact_order_line (
  order_id     INT,
  line_no      INT,
  date_key     INT,
  customer_sk  INT,
  product_sk   INT,
  quantity     INT,
  line_amount  DECIMAL(10,2)
);

INSERT INTO mart.fact_order_line VALUES
  (5001, 1, 20260301,  2, 1, 2, 2000.00),
  (5001, 2, 20260301,  2, 2, 1,   75.00),
  (5002, 1, 20260303,  3, 3, 1,  180.50),
  (5003, 1, 20260305,  6, 2, 1,   75.00),
  (5005, 1, 20260312,  8, 1, 1, 1000.00),
  (5005, 2, 20260312,  8, 4, 1,  300.00),
  (5007, 1, 20260320, 10, 2, 3,  240.00),
  (5008, 1, 20260325,  3, 1, 1, 1000.00),
  (5008, 2, 20260325,  3, 5, 1,   55.00),
  (5011, 1, 20260406,  8, 6, 2,  600.00);

-- Order lines waiting to be loaded. Customer 109 and product P6
-- are late-arriving dimension members, and
-- order 5014 arrives after customer 102's tier changed.
CREATE TABLE mart.order_line_stg (
  order_id     INT,
  line_no      INT,
  order_ts     TIMESTAMP,
  customer_id  INT,
  product_id   VARCHAR(7),
  quantity     INT,
  line_amount  DECIMAL(10,2)
);

INSERT INTO mart.order_line_stg VALUES
  (5013, 1, TIMESTAMP '2026-04-10 10:00:00', 109, 'P3', 1, 180.50),
  (5013, 2, TIMESTAMP '2026-04-10 10:00:00', 109, 'P6', 1,  45.00),
  (5014, 1, TIMESTAMP '2026-03-28 15:00:00', 102, 'P2', 2, 160.00);

-- Periodic snapshot fact. Grain: one row per product per day.
CREATE TABLE mart.fact_inventory_daily (
  date_key    INT,
  product_sk  INT,
  on_hand     INT
);

INSERT INTO mart.fact_inventory_daily VALUES
  (20260329, 1, 10), (20260330, 1,  8), (20260331, 1,  7),
  (20260329, 2, 20), (20260330, 2, 20), (20260331, 2, 17);

-- Accumulating snapshot fact. Grain: one row per order, updated
-- as the order reaches each milestone (NULL = not reached yet).
CREATE TABLE mart.fact_order_fulfillment (
  order_id        INT,
  placed_date     DATE,
  paid_date       DATE,
  shipped_date    DATE,
  delivered_date  DATE
);

INSERT INTO mart.fact_order_fulfillment VALUES
  (5001, DATE '2026-03-01', DATE '2026-03-01',
         DATE '2026-03-02', DATE '2026-03-04'),
  (5002, DATE '2026-03-03', DATE '2026-03-03',
         DATE '2026-03-05', NULL),
  (5005, DATE '2026-03-12', DATE '2026-03-12',
         DATE '2026-03-15', DATE '2026-03-18'),
  (5006, DATE '2026-03-15', NULL, NULL, NULL);

-- Many-to-many: an order can use several promotions.
-- Grain: one row per (order, promotion); weights per order sum to 1.
-- Order 5007's code 'SPRING10' matches no promotion (likely a typo
-- of SPRING_10, unconfirmed), so it is held back: no bridge row.
CREATE TABLE mart.bridge_order_promo (
  order_id    INT,
  promo_code  VARCHAR(12),
  weight      DECIMAL(5,4)
);

INSERT INTO mart.bridge_order_promo VALUES
  (5001, 'SPRING_10', 1.0000),
  (5005, 'VIP20',     0.5000),
  (5005, 'FREESHIP',  0.5000),
  (5008, 'SPRING_10', 1.0000),
  (5011, 'VIP20',     1.0000);

-- Raw events: payload kept as JSON text, as received.
CREATE TABLE mart.events_raw (
  event_id    INT,
  event_type  VARCHAR(20),
  event_ts    TIMESTAMP,
  payload     VARCHAR(200)
);

INSERT INTO mart.events_raw VALUES
  (1, 'add_to_cart', TIMESTAMP '2026-03-01 09:00:00',
      '{"v": 1, "sku": "P1", "qty": 1}'),
  (2, 'page_view',   TIMESTAMP '2026-03-01 09:01:00',
      '{"v": 1, "url": "/p/P2"}'),
  (3, 'add_to_cart', TIMESTAMP '2026-03-01 09:02:00',
      '{"v": 1, "sku": "P2", "qty": 2, "gift": true}'),
  (4, 'add_to_cart', TIMESTAMP '2026-03-01 09:03:00',
      '{"v": 2, "sku": "P3", "quantity": 1}');

-- Boundary probes for validity-range joins.
CREATE TABLE mart.probe_ts (
  customer_id  INT,
  probe_ts     TIMESTAMP
);

INSERT INTO mart.probe_ts VALUES
  (105, TIMESTAMP '2026-01-10 09:29:59'),
  (105, TIMESTAMP '2026-01-10 09:30:00'),
  (109, TIMESTAMP '2026-03-01 00:00:00');
