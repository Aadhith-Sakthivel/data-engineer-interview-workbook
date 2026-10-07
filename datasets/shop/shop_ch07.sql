-- Shared dataset: shop (tables added in Chapter 7)
-- Load after shop_ch01.sql .. shop_ch06.sql.
-- Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.
-- On Spark, Chapter 7's MERGE/UPDATE/DELETE statements need a
-- table format that supports them. They were verified with
-- Delta Lake (3.3.3 on Spark 3.5, 4.0.1 on Spark 4.0) and
-- spark.sql.sources.default=delta, so these plain CREATE TABLE
-- statements create Delta tables.
-- DML questions change these tables: reload this script to reset.

-- Raw landing file: every column arrives as text.
-- Grain: one row per file line (line_no).
CREATE TABLE shop.order_landing (
  line_no      INT,
  order_id     VARCHAR(20),
  status       VARCHAR(20),
  order_total  VARCHAR(20)
);

INSERT INTO shop.order_landing VALUES
  (1, '5010', 'cancelled',   '45.00'),
  (2, '5011', ' Shipped ',   '610.00'),
  (3, '',     'PLACED',      '99.00'),
  (4, '5012', 'DELIVERED',   'N/A'),
  (5, '5013', 'RETURNED',    '20.00'),
  (6, '5012', 'delivered',   '150.00');

-- Typed change feed landed from the order system.
-- Grain: one row per landed change record (feed_id, assigned
-- in arrival order). updated_ts = source modification time;
-- landed_ts = arrival time; op: U = upsert, D = delete.
-- Edge cases: rows 1-2 were loaded by the previous run;
-- row 3 sits exactly on the previous watermark; row 5 is late
-- (updated before the watermark, landed after it); rows 12/13
-- are a duplicate delivery; rows 15/16 tie on updated_ts;
-- row 11 has no updated_ts; row 17 references customer 110,
-- unknown to the dimension; row 18 sits exactly on the next
-- cutoff.
CREATE TABLE shop.order_feed (
  feed_id      INT,
  order_id     INT,
  customer_id  INT,
  status       VARCHAR(12),
  order_total  DECIMAL(10,2),
  updated_ts   TIMESTAMP,
  op           VARCHAR(1),
  landed_ts    TIMESTAMP
);

INSERT INTO shop.order_feed VALUES
  ( 1, 5013, 101, 'PLACED',     50.00,
       TIMESTAMP '2026-03-31 17:00:00', 'U',
       TIMESTAMP '2026-03-31 17:05:00'),
  ( 2, 5009, 108, 'PLACED',    260.00,
       TIMESTAMP '2026-03-31 18:30:00', 'U',
       TIMESTAMP '2026-03-31 18:35:00'),
  ( 3, 5010, 104, 'PLACED',     45.00,
       TIMESTAMP '2026-04-01 00:00:00', 'U',
       TIMESTAMP '2026-04-01 00:05:00'),
  ( 4, 5003, 104, 'SHIPPED',    75.00,
       TIMESTAMP '2026-04-01 08:00:00', 'U',
       TIMESTAMP '2026-04-01 08:02:00'),
  ( 5, 5002, 102, 'SHIPPED',   180.50,
       TIMESTAMP '2026-03-31 23:58:00', 'U',
       TIMESTAMP '2026-04-02 06:00:00'),
  ( 6, 5010, 104, 'CANCELLED',  45.00,
       TIMESTAMP '2026-04-02 07:55:00', 'U',
       TIMESTAMP '2026-04-02 08:00:00'),
  ( 7, 5007, 106, 'SHIPPED',   430.00,
       TIMESTAMP '2026-04-03 10:00:00', 'U',
       TIMESTAMP '2026-04-03 10:01:00'),
  ( 8, 5009, 108, 'PLACED',    260.00,
       TIMESTAMP '2026-04-04 09:00:00', 'U',
       TIMESTAMP '2026-04-04 09:01:00'),
  ( 9, 5013, 101, 'PLACED',     50.00,
       TIMESTAMP '2026-04-04 11:00:00', 'D',
       TIMESTAMP '2026-04-04 11:01:00'),
  (10, 5008, 102, 'DELIVERED', 999.99,
       TIMESTAMP '2026-04-05 12:00:00', 'U',
       TIMESTAMP '2026-04-05 12:01:00'),
  (11, 5009, 108, 'CANCELLED', 260.00,
       NULL,                            'U',
       TIMESTAMP '2026-04-06 09:00:00'),
  (12, 5011, 105, 'PLACED',    610.00,
       TIMESTAMP '2026-04-06 13:20:00', 'U',
       TIMESTAMP '2026-04-06 13:21:00'),
  (13, 5011, 105, 'PLACED',    610.00,
       TIMESTAMP '2026-04-06 13:20:00', 'U',
       TIMESTAMP '2026-04-06 13:25:00'),
  (14, 5011, 105, 'SHIPPED',   610.00,
       TIMESTAMP '2026-04-08 09:00:00', 'U',
       TIMESTAMP '2026-04-08 09:01:00'),
  (15, 5012, 106, 'SHIPPED',   150.00,
       TIMESTAMP '2026-04-09 12:00:00', 'U',
       TIMESTAMP '2026-04-09 12:01:00'),
  (16, 5012, 106, 'DELIVERED', 150.00,
       TIMESTAMP '2026-04-09 12:00:00', 'U',
       TIMESTAMP '2026-04-09 12:02:00'),
  (17, 5014, 110, 'PLACED',     88.00,
       TIMESTAMP '2026-04-09 20:00:00', 'U',
       TIMESTAMP '2026-04-09 20:01:00'),
  (18, 5001, 101, 'DELIVERED', 2400.00,
       TIMESTAMP '2026-04-10 00:00:00', 'U',
       TIMESTAMP '2026-04-10 00:01:00');

-- Append-only archive of the feed. A previous attempt copied
-- feed rows 1-5 and then failed.
CREATE TABLE shop.order_feed_hist (
  feed_id      INT,
  order_id     INT,
  customer_id  INT,
  status       VARCHAR(12),
  order_total  DECIMAL(10,2),
  updated_ts   TIMESTAMP,
  op           VARCHAR(1),
  landed_ts    TIMESTAMP
);

INSERT INTO shop.order_feed_hist
SELECT * FROM shop.order_feed WHERE feed_id <= 5;

-- Warehouse target: one row per order (business key order_id),
-- state as of the previous load (watermark 2026-04-01 00:00 in
-- shop.load_audit). deleted_ts NULL = active (soft delete).
CREATE TABLE shop.dw_orders (
  order_id     INT,
  customer_id  INT,
  status       VARCHAR(12),
  order_total  DECIMAL(10,2),
  updated_ts   TIMESTAMP,
  deleted_ts   TIMESTAMP
);

INSERT INTO shop.dw_orders VALUES
  (5001, 101, 'DELIVERED', 2400.00,
         TIMESTAMP '2026-03-10 09:00:00', NULL),
  (5002, 102, 'PLACED',     180.50,
         TIMESTAMP '2026-03-03 14:40:00', NULL),
  (5003, 104, 'PLACED',      75.00,
         TIMESTAMP '2026-03-05 11:05:00', NULL),
  (5004, 103, 'CANCELLED',  560.00,
         TIMESTAMP '2026-03-09 08:00:00', NULL),
  (5005, 105, 'DELIVERED', 1320.00,
         TIMESTAMP '2026-03-18 10:00:00', NULL),
  (5006, 101, 'PLACED',      95.00,
         TIMESTAMP '2026-03-15 16:30:00', NULL),
  (5007, 106, 'PLACED',     430.00,
         TIMESTAMP '2026-03-20 10:10:00', NULL),
  (5008, 102, 'SHIPPED',    999.99,
         TIMESTAMP '2026-03-28 09:00:00', NULL),
  (5009, 108, 'PLACED',     260.00,
         TIMESTAMP '2026-03-31 18:30:00', NULL),
  (5013, 101, 'PLACED',      50.00,
         TIMESTAMP '2026-03-31 17:00:00', NULL);

-- Customer dimension, SCD Type 2 on loyalty_tier, Type 1 on
-- email. Grain: one row per customer version.
-- customer_sk = surrogate key (one per version);
-- customer_id = business key. Validity is half-open:
-- [valid_from, valid_to); 9999-12-31 marks the current row.
-- History matches shop.customer_changes (Chapter 5).
-- inferred = 'Y' for placeholder rows (Question 104).
CREATE TABLE shop.dim_customer (
  customer_sk   INT,
  customer_id   INT,
  email         VARCHAR(200),
  loyalty_tier  VARCHAR(10),
  valid_from    TIMESTAMP,
  valid_to      TIMESTAMP,
  inferred      VARCHAR(1)
);

INSERT INTO shop.dim_customer VALUES
  ( 1, 101, 'asha.m@example.com',   'SILVER',
        TIMESTAMP '2024-01-15 10:00:00',
        TIMESTAMP '2025-06-01 09:00:00', 'N'),
  ( 2, 101, 'asha.m@example.com',   'GOLD',
        TIMESTAMP '2025-06-01 09:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  ( 3, 102, 'd.okafor@example.com', 'SILVER',
        TIMESTAMP '2024-03-02 11:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  ( 4, 103, NULL,                   NULL,
        TIMESTAMP '2024-06-20 00:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  ( 5, 104, 'rahul.v@example.com',  'BRONZE',
        TIMESTAMP '2025-02-11 12:00:00',
        TIMESTAMP '2025-11-20 08:00:00', 'N'),
  ( 6, 104, 'rahul.v@example.com',  NULL,
        TIMESTAMP '2025-11-20 08:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  ( 7, 105, 'sofia.r@example.com',  'SILVER',
        TIMESTAMP '2025-05-30 10:00:00',
        TIMESTAMP '2026-01-10 09:30:00', 'N'),
  ( 8, 105, 'sofia.r@example.com',  'GOLD',
        TIMESTAMP '2026-01-10 09:30:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  ( 9, 106, 'k.sato@example.com',   'SILVER',
        TIMESTAMP '2025-09-08 14:00:00',
        TIMESTAMP '2026-02-01 09:00:00', 'N'),
  (10, 106, 'k.sato@example.com',   'BRONZE',
        TIMESTAMP '2026-02-01 09:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N'),
  (11, 108, 'l.moreau@example.com', 'SILVER',
        TIMESTAMP '2026-01-19 16:00:00',
        TIMESTAMP '9999-12-31 00:00:00', 'N');

-- Full extract of the source customer system taken at
-- 2026-04-02 00:00:00. Grain: one row per customer.
-- Changes vs the dimension: 102 SILVER -> GOLD; 104 NULL ->
-- BRONZE; 105 new email; 109 is new. 101, 103, 106, 108
-- are unchanged.
CREATE TABLE shop.customer_snapshot (
  customer_id   INT,
  email         VARCHAR(200),
  loyalty_tier  VARCHAR(10)
);

INSERT INTO shop.customer_snapshot VALUES
  (101, 'asha.m@example.com',     'GOLD'),
  (102, 'd.okafor@example.com',   'GOLD'),
  (103, NULL,                     NULL),
  (104, 'rahul.v@example.com',    'BRONZE'),
  (105, 'sofia.ruiz@example.com', 'GOLD'),
  (106, 'k.sato@example.com',     'BRONZE'),
  (108, 'l.moreau@example.com',   'SILVER'),
  (109, 'p.nair@example.com',     'SILVER');
