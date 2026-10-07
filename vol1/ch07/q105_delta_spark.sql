-- Vol. 1, Chapter 7, Question 105 (WHEN NOT MATCHED BY SOURCE)
-- Dialect: Spark SQL on Delta Lake only; PostgreSQL 16 rejects it.
MERGE INTO shop.dw_orders t
USING shop.orders s
ON t.order_id = s.order_id
WHEN NOT MATCHED BY SOURCE AND t.deleted_ts IS NULL
  THEN UPDATE SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00';
