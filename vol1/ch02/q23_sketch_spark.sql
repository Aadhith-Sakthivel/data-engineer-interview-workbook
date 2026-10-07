-- Vol. 1, Chapter 2, Question 23 (HLL sketch roll-up)
-- Spark SQL 3.5+ only (hll_* functions). Verified on Spark 3.5.9 and 4.0.4.
WITH daily AS (
  SELECT CAST(order_ts AS DATE)     AS order_date,
         hll_sketch_agg(customer_id) AS sketch
  FROM shop.orders
  WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
    AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
  GROUP BY CAST(order_ts AS DATE)
)
SELECT hll_sketch_estimate(hll_union_agg(sketch))
         AS monthly_customers
FROM daily;
