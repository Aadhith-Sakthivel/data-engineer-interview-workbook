-- Vol. 1, Chapter 7, Question 106 (run reconciliation. Continues from Questions 99-100.)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
SELECT
  (SELECT COUNT(*) FROM shop.order_feed
   WHERE updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
     AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00')
                                         AS extracted,
  (SELECT COUNT(*) FROM shop.order_batch) AS batch_keys,
  (SELECT COUNT(*) FROM shop.order_batch
   WHERE change_type = 'INSERT')         AS inserts,
  (SELECT COUNT(*) FROM shop.dw_orders)  AS tgt_rows,
  (SELECT COUNT(*) FROM shop.order_batch b
   WHERE b.op = 'U'
     AND NOT EXISTS (
       SELECT 1 FROM shop.dw_orders t
       WHERE t.order_id = b.order_id
         AND t.customer_id IS NOT DISTINCT FROM b.customer_id
         AND t.status      IS NOT DISTINCT FROM b.status
         AND t.order_total IS NOT DISTINCT FROM b.order_total))
                                         AS missing;
