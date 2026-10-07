-- Chapter 8, PostgreSQL 16 only: indexes, a partitioned copy,
-- and statistics. Load after shop_ch08.sql.

CREATE INDEX ix_of_status    ON shop.order_facts (status);
CREATE INDEX ix_of_date      ON shop.order_facts (order_date);
CREATE INDEX ix_of_cust_date ON shop.order_facts (customer_id, order_date);

-- Same rows, range-partitioned by month (declarative partitioning).
CREATE TABLE shop.order_facts_p (
  order_id     INT,
  customer_id  INT,
  store_id     INT,
  order_date   DATE,
  order_month  DATE,
  status       VARCHAR(12),
  amount       DECIMAL(10,2)
) PARTITION BY RANGE (order_month);

CREATE TABLE shop.order_facts_p_2026_01 PARTITION OF shop.order_facts_p
  FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
CREATE TABLE shop.order_facts_p_2026_02 PARTITION OF shop.order_facts_p
  FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
CREATE TABLE shop.order_facts_p_2026_03 PARTITION OF shop.order_facts_p
  FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');
CREATE TABLE shop.order_facts_p_2026_04 PARTITION OF shop.order_facts_p
  FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');

INSERT INTO shop.order_facts_p SELECT * FROM shop.order_facts;

ANALYZE shop.stores;
ANALYZE shop.order_facts;
ANALYZE shop.order_facts_p;
