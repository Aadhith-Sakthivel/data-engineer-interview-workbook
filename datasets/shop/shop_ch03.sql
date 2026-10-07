-- Shared dataset: shop (tables added in Chapter 3)
-- Load after shop_ch01.sql and shop_ch02.sql.
-- Portable: PostgreSQL 16 and Spark SQL 3.5 / 4.0.

-- Order lines. Key: (order_id, line_no)
CREATE TABLE shop.order_items (
  order_id    INT,
  line_no     INT,
  product_id  VARCHAR(4),
  quantity    INT
);

INSERT INTO shop.order_items VALUES
  (5001, 1, 'P1', 2), (5001, 2, 'P2', 1),
  (5002, 1, 'P3', 1),
  (5003, 1, 'P2', 1),
  (5005, 1, 'P1', 1), (5005, 2, 'P4', 1),
  (5007, 1, 'P2', 3),
  (5008, 1, 'P1', 1), (5008, 2, 'P5', 1),
  (5011, 1, 'P4', 2);

-- Payments. An order can have several; one payment
-- (7008) arrived without an order reference.
CREATE TABLE shop.payments (
  payment_id  INT,
  order_id    INT,
  paid_ts     TIMESTAMP,
  amount      DECIMAL(10,2),
  method      VARCHAR(10)
);

INSERT INTO shop.payments VALUES
  (7001, 5001, TIMESTAMP '2026-03-01 09:20:00', 2000.00, 'CARD'),
  (7002, 5001, TIMESTAMP '2026-03-02 10:00:00',  200.00, 'VOUCHER'),
  (7003, 5002, TIMESTAMP '2026-03-03 14:45:00',  180.50, 'CARD'),
  (7004, 5005, TIMESTAMP '2026-03-12 08:05:00', 1200.00, 'CARD'),
  (7005, 5007, TIMESTAMP '2026-03-20 10:15:00',  387.00, 'UPI'),
  (7006, 5008, TIMESTAMP '2026-03-25 21:50:00',  949.99, 'CARD'),
  (7007, 5011, TIMESTAMP '2026-04-06 13:25:00',  490.00, 'CARD'),
  (7008, NULL, TIMESTAMP '2026-04-07 11:00:00',   75.00, 'BANK'),
  (7009, 5012, TIMESTAMP '2026-04-09 12:05:00',  150.00, 'UPI');

-- Effective-dated list prices. Half-open validity:
-- valid_from <= date < valid_to. 9999-12-31 = still current.
-- P5 deliberately contains an overlap (bad reference data).
CREATE TABLE shop.product_prices (
  product_id  VARCHAR(4),
  price       DECIMAL(10,2),
  valid_from  DATE,
  valid_to    DATE
);

INSERT INTO shop.product_prices VALUES
  ('P1', 1000.00, DATE '2026-01-01', DATE '9999-12-31'),
  ('P2',   75.00, DATE '2026-01-01', DATE '2026-03-20'),
  ('P2',   80.00, DATE '2026-03-20', DATE '9999-12-31'),
  ('P3',  180.50, DATE '2026-01-01', DATE '9999-12-31'),
  ('P4',  300.00, DATE '2026-01-01', DATE '9999-12-31'),
  ('P5',   50.00, DATE '2026-01-01', DATE '2026-04-01'),
  ('P5',   55.00, DATE '2026-03-15', DATE '9999-12-31');

-- Migrated copy of order_items on the target platform
CREATE TABLE shop.order_items_tgt (
  order_id    INT,
  line_no     INT,
  product_id  VARCHAR(4),
  quantity    INT
);

INSERT INTO shop.order_items_tgt VALUES
  (5001, 1, 'P1', 2), (5001, 2, 'P2', 1),
  (5002, 1, 'P3', 1),
  (5003, 1, 'P2', 1),
  (5005, 1, 'P1', 1), (5005, 2, 'P4', 3),
  (5007, 1, 'P2', NULL),
  (5008, 2, 'P5', 1),
  (5011, 1, 'P4', 2), (5011, 3, 'P4', 1);
