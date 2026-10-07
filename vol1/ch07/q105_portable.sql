-- Vol. 1, Chapter 7, Question 105 (soft delete from full snapshot (portable))
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dw_orders t
USING (SELECT d.order_id
       FROM shop.dw_orders d
       WHERE d.deleted_ts IS NULL
         AND NOT EXISTS (SELECT 1 FROM shop.orders s
                         WHERE s.order_id = d.order_id)) g
ON t.order_id = g.order_id
WHEN MATCHED THEN
  UPDATE SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00';
