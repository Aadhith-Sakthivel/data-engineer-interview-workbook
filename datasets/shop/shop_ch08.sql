-- Shared dataset: shop (tables added in Chapter 8)
-- Load after shop_ch01.sql .. shop_ch07.sql (needs shop.calendar).
-- Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.
-- Engine-specific physical design (indexes, partitioned copies)
-- is in shop_ch08_postgres.sql and shop_ch08_spark.sql.
--
-- The data is generated deterministically from a digits table,
-- so every engine builds identical rows. 30,000 rows is small
-- on purpose: plan SHAPES are what matter, and at this size
-- PostgreSQL's ANALYZE reads every row, so its statistics (and
-- therefore its plans) are reproducible.

CREATE TABLE shop.digits (d INT);

INSERT INTO shop.digits VALUES
  (0), (1), (2), (3), (4), (5), (6), (7), (8), (9);

-- Stores. Grain: one row per store (store_id 1-20).
CREATE TABLE shop.stores (
  store_id  INT,
  region    VARCHAR(10)
);

INSERT INTO shop.stores
SELECT n + 1,
       CASE WHEN n < 5  THEN 'NORTH'
            WHEN n < 10 THEN 'SOUTH'
            WHEN n < 15 THEN 'EAST'
            ELSE 'WEST' END
FROM (SELECT a.d + 10 * b.d AS n
      FROM shop.digits a, shop.digits b) s
WHERE n < 20;

-- Order fact table. Grain: one row per order (order_id).
-- 30,000 orders, 250 per day from 2026-01-01 to 2026-04-30.
-- n (0-29999) picks the day (n % 120); q = FLOOR(n / 120)
-- (0-249) varies the other columns within a day.
-- 3,001 customers with 9-10 orders each; store 1 receives
-- 40% of orders (deliberate skew), stores 2-20 share the
-- rest; status: DELIVERED 60%,
-- SHIPPED 30%, CANCELLED 10% less 30 RETURNED rows.
CREATE TABLE shop.order_facts (
  order_id     INT,
  customer_id  INT,
  store_id     INT,
  order_date   DATE,
  order_month  DATE,
  status       VARCHAR(12),
  amount       DECIMAL(10,2)
);

INSERT INTO shop.order_facts
SELECT g.n + 100001,
       g.n % 3001 + 1,
       CASE WHEN g.q % 5 < 2 THEN 1
            ELSE CAST(FLOOR(g.q / 5.0) AS INT) % 19 + 2 END,
       c.cal_date,
       c.month_start,
       CASE WHEN g.n % 1000 = 7 THEN 'RETURNED'
            WHEN g.q % 10 = 0   THEN 'CANCELLED'
            WHEN g.q % 10 < 4   THEN 'SHIPPED'
            ELSE 'DELIVERED' END,
       CAST((g.n * 37) % 50000 AS DECIMAL(10,2)) / 100
FROM (SELECT x.n, CAST(FLOOR(x.n / 120.0) AS INT) AS q
      FROM (SELECT a.d + 10 * b.d + 100 * c.d + 1000 * e.d
                     + 10000 * t.d AS n
            FROM shop.digits a, shop.digits b, shop.digits c,
                 shop.digits e, shop.digits t
            WHERE t.d < 3) x) g
JOIN shop.calendar c
  ON c.day_seq = g.n % 120 + 1;

-- Pre-aggregated daily summary (Question 114).
-- Grain: one row per order_date and store_id, non-cancelled
-- orders only. customers is a distinct count: not additive.
CREATE TABLE shop.daily_store_sales AS
SELECT order_date, store_id,
       COUNT(*)                    AS orders,
       SUM(amount)                 AS revenue,
       COUNT(DISTINCT customer_id) AS customers
FROM shop.order_facts
WHERE status <> 'CANCELLED'
GROUP BY order_date, store_id;
