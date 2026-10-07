-- Vol. 1, Chapter 7, Question 100 (MERGE from raw window, intentionally incorrect. Fresh load.)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dw_orders t
USING (SELECT * FROM shop.order_feed
       WHERE updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
         AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00') s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET status = s.status
WHEN NOT MATCHED THEN
  INSERT (order_id, customer_id, status, order_total,
          updated_ts, deleted_ts)
  VALUES (s.order_id, s.customer_id, s.status,
          s.order_total, s.updated_ts, NULL);
