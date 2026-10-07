-- Vol. 1, Chapter 7, Question 108 (capstone: MERGE)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
MERGE INTO shop.dw_orders t
USING shop.order_batch s
ON t.order_id = s.order_id
WHEN MATCHED AND s.op = 'D'
 AND t.deleted_ts IS NULL
 AND s.updated_ts > t.updated_ts
  THEN UPDATE SET deleted_ts = s.updated_ts
WHEN MATCHED AND s.op = 'U'
 AND s.updated_ts > t.updated_ts
 AND (t.customer_id IS DISTINCT FROM s.customer_id
      OR t.status      IS DISTINCT FROM s.status
      OR t.order_total IS DISTINCT FROM s.order_total
      OR t.deleted_ts IS NOT NULL)
  THEN UPDATE SET customer_id = s.customer_id,
                  status      = s.status,
                  order_total = s.order_total,
                  updated_ts  = s.updated_ts,
                  deleted_ts  = NULL
WHEN NOT MATCHED AND s.op = 'U' THEN
  INSERT (order_id, customer_id, status, order_total,
          updated_ts, deleted_ts)
  VALUES (s.order_id, s.customer_id, s.status,
          s.order_total, s.updated_ts, NULL);
