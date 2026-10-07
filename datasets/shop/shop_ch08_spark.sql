-- Chapter 8, Spark SQL 3.5 / 4.0 only: a Parquet copy of
-- shop.order_facts partitioned by month. Load after shop_ch08.sql.
-- The partition column must come last in a partitioned CTAS.

CREATE TABLE shop.order_facts_p
USING PARQUET
PARTITIONED BY (order_month)
AS SELECT order_id, customer_id, store_id, order_date,
          status, amount, order_month
   FROM shop.order_facts;
