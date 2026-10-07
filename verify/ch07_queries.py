# Chapter 7 steps. S = named SQL steps; T = tests.
# Each test starts from a fresh load of shop_ch07.sql (and a
# fresh shop.load_audit) and runs its steps in order.
# Prefixes: "PG:...|SPARK:..." engine variants; "SPARKONLY:";
# "PGONLY:".
S = {}
T = {}

S["q93_clean"] = """
WITH typed AS (
  SELECT line_no,
         CASE WHEN regexp_like(TRIM(order_id), '^[0-9]+$')
              THEN CAST(TRIM(order_id) AS INT)
         END AS order_id,
         UPPER(TRIM(status)) AS status,
         CASE WHEN regexp_like(TRIM(order_total),
                               '^[0-9]+([.][0-9]{1,2})?$')
              THEN CAST(TRIM(order_total) AS DECIMAL(10,2))
         END AS order_total
  FROM shop.order_landing
)
SELECT line_no, order_id, status, order_total,
       CASE WHEN order_id IS NULL    THEN 'BAD_ID'
            WHEN order_total IS NULL THEN 'BAD_TOTAL'
            WHEN status IS NULL
              OR status NOT IN ('PLACED', 'SHIPPED',
                                'DELIVERED', 'CANCELLED')
                 THEN 'BAD_STATUS'
       END AS reject_reason
FROM typed
ORDER BY line_no;
"""
S["q93_cast"] = """
SELECT line_no, CAST(order_total AS DECIMAL(10,2)) AS total
FROM shop.order_landing;
"""
S["q93_trycast"] = """SPARKONLY:
SELECT line_no, try_cast(order_total AS DECIMAL(10,2)) AS total
FROM shop.order_landing ORDER BY line_no;
"""
T["q93"] = ["q93_clean", "q93_cast", "q93_trycast"]

S["q94_exact"] = """
SELECT order_id, updated_ts, status, COUNT(*) AS copies
FROM shop.order_feed
GROUP BY order_id, customer_id, status, order_total,
         updated_ts, op
HAVING COUNT(*) > 1;
"""
S["q94_conflict"] = """
SELECT order_id, updated_ts, COUNT(*) AS versions
FROM (SELECT DISTINCT order_id, customer_id, status,
             order_total, updated_ts, op
      FROM shop.order_feed) d
GROUP BY order_id, updated_ts
HAVING COUNT(*) > 1;
"""
S["q94_distinct_all"] = """
SELECT (SELECT COUNT(*) FROM shop.order_feed) AS all_rows,
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM shop.order_feed) a) AS distinct_all,
       (SELECT COUNT(*) FROM (SELECT DISTINCT order_id, customer_id, status,
          order_total, updated_ts, op FROM shop.order_feed) b) AS distinct_business
"""
T["q94"] = ["q94_exact", "q94_conflict", "q94_distinct_all"]

S["q95_latest"] = """
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
  WHERE updated_ts IS NOT NULL
)
SELECT order_id, feed_id, status, updated_ts
FROM ranked
WHERE rn = 1 AND order_id IN (5009, 5011, 5012)
ORDER BY order_id;
"""
S["q95_nonull_filter"] = """
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
)
SELECT order_id, feed_id, status, updated_ts
FROM ranked
WHERE rn = 1 AND order_id = 5009
"""
S["q95_nullslast"] = """
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC NULLS LAST, feed_id DESC) AS rn
  FROM shop.order_feed f
)
SELECT order_id, feed_id, status, updated_ts
FROM ranked
WHERE rn = 1 AND order_id = 5009
"""
S["q95_all_keys"] = """
WITH ranked AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
  WHERE updated_ts IS NOT NULL
)
SELECT COUNT(*) AS keys FROM ranked WHERE rn = 1
"""
T["q95"] = ["q95_latest", "q95_nonull_filter", "q95_nullslast",
            "q95_all_keys"]

S["q96_window"] = """
SELECT feed_id, order_id, updated_ts
FROM shop.order_feed
WHERE updated_ts >= (SELECT MAX(loaded_through)
                     FROM shop.load_audit
                     WHERE table_name = 'shop.orders')
  AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
ORDER BY updated_ts, feed_id;
"""
S["q96_excluded"] = """
SELECT feed_id, order_id, updated_ts FROM shop.order_feed
WHERE NOT (updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
           AND updated_ts < TIMESTAMP '2026-04-10 00:00:00')
   OR updated_ts IS NULL
ORDER BY feed_id
"""
S["q96_closed_both"] = """
SELECT COUNT(*) AS n FROM shop.order_feed
WHERE updated_ts > TIMESTAMP '2026-04-01 00:00:00'
  AND updated_ts <= TIMESTAMP '2026-04-10 00:00:00'
"""
T["q96"] = ["q96_window", "q96_excluded", "q96_closed_both"]

S["q97_lookback"] = """
WITH wm AS (
  SELECT MAX(loaded_through) AS hwm
  FROM shop.load_audit
  WHERE table_name = 'shop.orders'
)
SELECT f.feed_id, f.order_id, f.updated_ts,
       CASE WHEN t.order_id IS NULL THEN 'NEW'
            ELSE 'LOADED' END AS in_target
FROM shop.order_feed f
CROSS JOIN wm
LEFT JOIN shop.dw_orders t
  ON  t.order_id   = f.order_id
  AND t.updated_ts = f.updated_ts
WHERE f.updated_ts >= wm.hwm - INTERVAL '1' DAY
  AND f.updated_ts <  wm.hwm
ORDER BY f.feed_id;
"""
S["q97_landed"] = """
SELECT COUNT(*) AS n FROM shop.order_feed
WHERE landed_ts >= TIMESTAMP '2026-04-01 00:00:00'
  AND landed_ts <  TIMESTAMP '2026-04-10 00:00:00'
"""
T["q97"] = ["q97_lookback", "q97_landed"]

S["q98_naive"] = """
INSERT INTO shop.order_feed_hist
SELECT * FROM shop.order_feed
WHERE landed_ts >= TIMESTAMP '2026-04-01 00:00:00';
"""
S["q98_idem"] = """
INSERT INTO shop.order_feed_hist
SELECT f.*
FROM shop.order_feed f
WHERE f.landed_ts >= TIMESTAMP '2026-04-01 00:00:00'
  AND NOT EXISTS (SELECT 1
                  FROM shop.order_feed_hist h
                  WHERE h.feed_id = f.feed_id);
"""
S["q98_check"] = """
SELECT COUNT(*) AS hist_rows,
       COUNT(DISTINCT feed_id) AS distinct_ids
FROM shop.order_feed_hist;
"""
T["q98_naive"] = ["q98_check", "q98_naive", "q98_check"]
T["q98_idem"] = ["q98_idem", "q98_check", "q98_idem", "q98_check"]

S["q99_drop"] = """
DROP TABLE IF EXISTS shop.order_batch;
"""
S["q99_batch"] = """
CREATE TABLE shop.order_batch AS
WITH w AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_ts DESC, feed_id DESC) AS rn
  FROM shop.order_feed f
  WHERE updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
    AND updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
)
SELECT w.order_id, w.customer_id, w.status, w.order_total,
       w.updated_ts, w.op,
       CASE WHEN w.op = 'D'         THEN 'DELETE'
            WHEN t.order_id IS NULL THEN 'INSERT'
            WHEN t.customer_id IS DISTINCT FROM w.customer_id
              OR t.status      IS DISTINCT FROM w.status
              OR t.order_total IS DISTINCT FROM w.order_total
                 THEN 'UPDATE'
            ELSE 'UNCHANGED'
       END AS change_type
FROM w
LEFT JOIN shop.dw_orders t ON t.order_id = w.order_id
WHERE w.rn = 1;
"""
S["q99_show"] = """
SELECT order_id, status, order_total, change_type
FROM shop.order_batch
ORDER BY order_id;
"""
S["q99_hash"] = """
WITH h AS (
  SELECT b.order_id,
         md5(concat_ws('|',
           COALESCE(CAST(b.customer_id AS VARCHAR(20)), '~'),
           COALESCE(b.status, '~'),
           COALESCE(CAST(b.order_total AS VARCHAR(20)), '~')))
           AS src_hash,
         md5(concat_ws('|',
           COALESCE(CAST(t.customer_id AS VARCHAR(20)), '~'),
           COALESCE(t.status, '~'),
           COALESCE(CAST(t.order_total AS VARCHAR(20)), '~')))
           AS tgt_hash
  FROM shop.order_batch b
  JOIN shop.dw_orders t ON t.order_id = b.order_id
  WHERE b.op = 'U'
)
SELECT order_id,
       CASE WHEN src_hash = tgt_hash THEN 'SAME'
            ELSE 'DIFF' END AS by_hash
FROM h
ORDER BY order_id;
"""
S["q99_hash_values"] = """
SELECT order_id, md5(concat_ws('|',
           COALESCE(CAST(customer_id AS VARCHAR(20)), '~'),
           COALESCE(status, '~'),
           COALESCE(CAST(order_total AS VARCHAR(20)), '~'),
           COALESCE(CAST(updated_ts AS VARCHAR(30)), '~'))) AS h
FROM shop.dw_orders ORDER BY order_id
"""
S["q99_ws_null"] = """
SELECT concat_ws('|', 'A', NULL, 'B') AS x,
       concat_ws('|', 'A', 'B', NULL) AS y,
       CASE WHEN md5(concat_ws('|', 'A', NULL, 'B'))
               = md5(concat_ws('|', 'A', 'B', NULL))
            THEN 'COLLIDE' ELSE 'OK' END AS z
"""
S["q99_neq"] = """
SELECT COUNT(*) AS n FROM shop.dim_customer d
JOIN shop.customer_snapshot s ON s.customer_id = d.customer_id
WHERE d.valid_to = TIMESTAMP '9999-12-31 00:00:00'
  AND d.loyalty_tier <> s.loyalty_tier
"""
S["q99_isdist"] = """
SELECT COUNT(*) AS n FROM shop.dim_customer d
JOIN shop.customer_snapshot s ON s.customer_id = d.customer_id
WHERE d.valid_to = TIMESTAMP '9999-12-31 00:00:00'
  AND d.loyalty_tier IS DISTINCT FROM s.loyalty_tier
"""
T["q99"] = ["q99_drop", "q99_batch", "q99_show", "q99_hash",
            "q99_hash_values", "q99_ws_null", "q99_neq", "q99_isdist"]

S["q100_raw"] = """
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
"""
S["q100_dupcheck"] = """
SELECT order_id, COUNT(*) AS copies
FROM shop.dw_orders
GROUP BY order_id
HAVING COUNT(*) > 1
ORDER BY order_id;
"""
S["q100_merge"] = """
MERGE INTO shop.dw_orders t
USING (SELECT * FROM shop.order_batch WHERE op = 'U') s
ON t.order_id = s.order_id
WHEN MATCHED AND (t.customer_id IS DISTINCT FROM s.customer_id
               OR t.status      IS DISTINCT FROM s.status
               OR t.order_total IS DISTINCT FROM s.order_total)
  THEN UPDATE SET customer_id = s.customer_id,
                  status      = s.status,
                  order_total = s.order_total,
                  updated_ts  = s.updated_ts
WHEN NOT MATCHED THEN
  INSERT (order_id, customer_id, status, order_total,
          updated_ts, deleted_ts)
  VALUES (s.order_id, s.customer_id, s.status,
          s.order_total, s.updated_ts, NULL);
"""
S["q100_show"] = """
SELECT order_id, status, updated_ts
FROM shop.dw_orders
WHERE updated_ts >= TIMESTAMP '2026-04-01 00:00:00'
ORDER BY order_id;
"""
S["q100_count"] = "SELECT COUNT(*) AS n FROM shop.dw_orders"
S["q100_dupmatch"] = """
MERGE INTO shop.dw_orders t
USING (SELECT 5003 AS order_id, 'SHIPPED' AS status
       UNION ALL
       SELECT 5003, 'SHIPPED') s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET status = s.status
"""
S["q100_parquet_mk"] = """SPARKONLY:
CREATE TABLE shop.pq_orders USING PARQUET AS SELECT * FROM shop.dw_orders
"""
S["q100_parquet_merge"] = """SPARKONLY:
MERGE INTO shop.pq_orders t USING (SELECT 5003 AS order_id, 'X' AS status) s
ON t.order_id = s.order_id WHEN MATCHED THEN UPDATE SET status = s.status
"""
S["q100_qualified_set"] = """
MERGE INTO shop.dw_orders t USING (SELECT 5003 AS order_id, 'SHIPPED' AS status) s
ON t.order_id = s.order_id WHEN MATCHED THEN UPDATE SET t.status = s.status
"""
S["q100_donothing"] = """
MERGE INTO shop.dw_orders t USING (SELECT 5003 AS order_id) s
ON t.order_id = s.order_id WHEN MATCHED THEN DO NOTHING
"""
S["q100_star"] = """
MERGE INTO shop.dw_orders t USING (SELECT * FROM shop.dw_orders WHERE order_id = 5003) s
ON t.order_id = s.order_id WHEN MATCHED THEN UPDATE SET *
"""
S["q100_bysource"] = """
MERGE INTO shop.dw_orders t USING (SELECT 5003 AS order_id) s
ON t.order_id = s.order_id WHEN NOT MATCHED BY SOURCE THEN DELETE
"""
S["q100_upd_from"] = """
UPDATE shop.dw_orders SET status = s.status
FROM shop.order_batch s WHERE s.order_id = shop.dw_orders.order_id AND 1 = 0
"""
S["q100_upd_subq"] = """
UPDATE shop.dw_orders SET status = status
WHERE order_id IN (SELECT order_id FROM shop.order_batch) AND 1 = 0
"""
S["q100_del_subq"] = """
DELETE FROM shop.dw_orders
WHERE order_id IN (SELECT order_id FROM shop.order_batch) AND 1 = 0
"""
S["q100_txn"] = "START TRANSACTION"
T["q100_raw"] = ["q100_raw", "q100_dupcheck"]
T["q100"] = ["q99_drop", "q99_batch", "q100_merge", "q100_show",
             "q100_count", "q100_dupcheck", "q100_merge", "q100_count",
             "q100_show"]
T["q100_dialect"] = ["q99_drop", "q99_batch", "q100_dupmatch",
                     "q100_parquet_mk", "q100_parquet_merge",
                     "q100_qualified_set", "q100_donothing",
                     "q100_star", "q100_bysource", "q100_upd_from",
                     "q100_upd_subq", "q100_del_subq", "q100_count"]

S["q101_scd1"] = """
MERGE INTO shop.dim_customer d
USING shop.customer_snapshot s
ON d.customer_id = s.customer_id
WHEN MATCHED AND d.email IS DISTINCT FROM s.email
  THEN UPDATE SET email = s.email;
"""
S["q101_show"] = """
SELECT customer_sk, customer_id, email
FROM shop.dim_customer
WHERE customer_id = 105
ORDER BY customer_sk;
"""
S["q101_all"] = """
SELECT COUNT(*) AS n,
       SUM(CASE WHEN email = 'sofia.ruiz@example.com' THEN 1 ELSE 0 END) AS new_email
FROM shop.dim_customer
"""
T["q101"] = ["q101_scd1", "q101_show", "q101_all", "q101_scd1",
             "q101_all"]

S["q102_close"] = """
MERGE INTO shop.dim_customer d
USING shop.customer_snapshot s
ON  d.customer_id = s.customer_id
AND d.valid_to = TIMESTAMP '9999-12-31 00:00:00'
WHEN MATCHED
 AND d.loyalty_tier IS DISTINCT FROM s.loyalty_tier
  THEN UPDATE SET valid_to = TIMESTAMP '2026-04-02 00:00:00';
"""
S["q102_open"] = """
INSERT INTO shop.dim_customer
SELECT (SELECT MAX(customer_sk) FROM shop.dim_customer)
         + ROW_NUMBER() OVER (ORDER BY s.customer_id),
       s.customer_id, s.email, s.loyalty_tier,
       TIMESTAMP '2026-04-02 00:00:00',
       TIMESTAMP '9999-12-31 00:00:00', 'N'
FROM shop.customer_snapshot s
WHERE NOT EXISTS (
  SELECT 1 FROM shop.dim_customer d
  WHERE d.customer_id = s.customer_id
    AND d.valid_to = TIMESTAMP '9999-12-31 00:00:00');
"""
S["q102_show"] = """
SELECT customer_sk AS sk, customer_id AS id,
       loyalty_tier AS tier, valid_from, valid_to
FROM shop.dim_customer
WHERE customer_id IN (102, 104, 109)
ORDER BY customer_sk;
"""
S["q102_check"] = """
SELECT COUNT(*) AS versions,
       SUM(CASE WHEN valid_to = TIMESTAMP '9999-12-31 00:00:00'
                THEN 1 ELSE 0 END) AS current_rows,
       COUNT(DISTINCT customer_id) AS customers
FROM shop.dim_customer
"""
S["q102_overlap"] = """
SELECT COUNT(*) AS overlaps
FROM shop.dim_customer a
JOIN shop.dim_customer b
  ON  a.customer_id = b.customer_id
  AND a.customer_sk < b.customer_sk
  AND a.valid_from < b.valid_to
  AND b.valid_from < a.valid_to
"""
T["q102"] = ["q102_close", "q102_open", "q102_show", "q102_check",
             "q102_overlap", "q102_close", "q102_open", "q102_check"]
T["q102_reversed"] = ["q102_open", "q102_close", "q102_check",
                      "q102_open", "q102_check", "q102_overlap"]
T["q102_crash"] = ["q102_close", "q102_check", "q102_close",
                   "q102_open", "q102_check"]

S["q103_lookup"] = """
SELECT o.order_id, o.customer_id AS cust, o.order_ts,
       COALESCE(d.customer_sk, -1) AS sk,
       d.loyalty_tier AS tier
FROM shop.orders o
LEFT JOIN shop.dim_customer d
  ON  d.customer_id = o.customer_id
  AND o.order_ts >= d.valid_from
  AND o.order_ts <  d.valid_to
WHERE o.customer_id IN (102, 104)
ORDER BY o.order_id;
"""
S["q103_current"] = """
SELECT o.order_id, d.customer_sk, d.loyalty_tier
FROM shop.orders o
JOIN shop.dim_customer d
  ON d.customer_id = o.customer_id
 AND d.valid_to = TIMESTAMP '9999-12-31 00:00:00'
WHERE o.customer_id IN (102, 104)
ORDER BY o.order_id
"""
S["q103_nodate"] = """
SELECT COUNT(*) AS n FROM shop.orders o
JOIN shop.dim_customer d ON d.customer_id = o.customer_id
"""
S["q103_all"] = """
SELECT COUNT(*) AS n, COUNT(DISTINCT o.order_id) AS orders,
       SUM(CASE WHEN d.customer_sk IS NULL THEN 1 ELSE 0 END) AS unknown
FROM shop.orders o
LEFT JOIN shop.dim_customer d
  ON  d.customer_id = o.customer_id
  AND o.order_ts >= d.valid_from
  AND o.order_ts <  d.valid_to
"""
T["q103"] = ["q102_close", "q102_open", "q103_lookup", "q103_current",
             "q103_nodate", "q103_all"]

S["q104_infer"] = """
INSERT INTO shop.dim_customer
SELECT (SELECT MAX(customer_sk) FROM shop.dim_customer)
         + ROW_NUMBER() OVER (ORDER BY f.customer_id),
       f.customer_id, NULL, NULL,
       TIMESTAMP '1900-01-01 00:00:00',
       TIMESTAMP '9999-12-31 00:00:00', 'Y'
FROM (SELECT DISTINCT customer_id
      FROM shop.order_feed
      WHERE customer_id IS NOT NULL) f
WHERE NOT EXISTS (SELECT 1 FROM shop.dim_customer d
                  WHERE d.customer_id = f.customer_id);
"""
S["q104_lookup5014"] = """
SELECT f.order_id, COALESCE(d.customer_sk, -1) AS customer_sk
FROM shop.order_feed f
LEFT JOIN shop.dim_customer d
  ON d.customer_id = f.customer_id
 AND f.updated_ts >= d.valid_from AND f.updated_ts < d.valid_to
WHERE f.feed_id = 17
"""
S["q104_arrive"] = """
MERGE INTO shop.dim_customer d
USING (SELECT 110 AS customer_id,
              'm.haddad@example.com' AS email,
              'BRONZE' AS loyalty_tier) s
ON d.customer_id = s.customer_id AND d.inferred = 'Y'
WHEN MATCHED THEN
  UPDATE SET email        = s.email,
             loyalty_tier = s.loyalty_tier,
             inferred     = 'N';
"""
S["q104_show"] = """
SELECT customer_sk AS sk, email, loyalty_tier AS tier,
       inferred
FROM shop.dim_customer
WHERE customer_id = 110;
"""
S["q104_show_from"] = """
SELECT valid_from, valid_to
FROM shop.dim_customer
WHERE customer_id = 110;
"""
T["q104"] = ["q104_lookup5014", "q104_infer", "q104_show",
             "q104_lookup5014", "q104_infer", "q104_arrive",
             "q104_show", "q104_arrive", "q104_show",
             "q104_show_from"]

S["q105_portable"] = """
MERGE INTO shop.dw_orders t
USING (SELECT d.order_id
       FROM shop.dw_orders d
       WHERE d.deleted_ts IS NULL
         AND NOT EXISTS (SELECT 1 FROM shop.orders s
                         WHERE s.order_id = d.order_id)) g
ON t.order_id = g.order_id
WHEN MATCHED THEN
  UPDATE SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00';
"""
S["q105_delta"] = """SPARKONLY:
MERGE INTO shop.dw_orders t
USING shop.orders s
ON t.order_id = s.order_id
WHEN NOT MATCHED BY SOURCE AND t.deleted_ts IS NULL
  THEN UPDATE SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00';
"""
S["q105_pgupdate"] = """PGONLY:
UPDATE shop.dw_orders t
SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00'
WHERE t.deleted_ts IS NULL
  AND NOT EXISTS (SELECT 1 FROM shop.orders s
                  WHERE s.order_id = t.order_id);
"""
S["q105_show"] = """
SELECT order_id, status, deleted_ts
FROM shop.dw_orders
WHERE deleted_ts IS NOT NULL;
"""
S["q105_empty"] = """
MERGE INTO shop.dw_orders t
USING (SELECT d.order_id
       FROM shop.dw_orders d
       WHERE d.deleted_ts IS NULL
         AND NOT EXISTS (SELECT 1 FROM shop.orders s
                         WHERE s.order_id = d.order_id
                           AND 1 = 0)) g
ON t.order_id = g.order_id
WHEN MATCHED THEN
  UPDATE SET deleted_ts = TIMESTAMP '2026-04-10 00:00:00'
"""
S["q105_countdel"] = """
SELECT COUNT(*) AS deleted FROM shop.dw_orders WHERE deleted_ts IS NOT NULL
"""
T["q105"] = ["q105_portable", "q105_show", "q105_portable",
             "q105_countdel"]
T["q105_delta"] = ["q105_delta", "q105_show", "q105_countdel"]
T["q105_pgupdate"] = ["q105_pgupdate", "q105_show", "q105_countdel"]
T["q105_empty"] = ["q105_empty", "q105_countdel"]

S["q106_recon"] = """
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
"""
S["q106_types"] = """
SELECT change_type, COUNT(*) AS n FROM shop.order_batch
GROUP BY change_type ORDER BY change_type
"""
T["q106"] = ["q99_drop", "q99_batch", "q106_types", "q100_merge",
             "q106_recon"]
T["q106_before"] = ["q99_drop", "q99_batch", "q106_recon"]

S["q107_audit"] = """
INSERT INTO shop.load_audit (table_name, loaded_through)
SELECT 'shop.orders', TIMESTAMP '2026-04-10 00:00:00'
WHERE NOT EXISTS (
  SELECT 1 FROM shop.load_audit
  WHERE table_name = 'shop.orders'
    AND loaded_through >= TIMESTAMP '2026-04-10 00:00:00');
"""
S["q107_show"] = """
SELECT table_name, loaded_through
FROM shop.load_audit
ORDER BY loaded_through;
"""
S["q107_fp"] = """
SELECT COUNT(*) AS n, SUM(order_total) AS total,
       SUM(CASE WHEN deleted_ts IS NULL THEN 1 ELSE 0 END) AS active
FROM shop.dw_orders
"""
S["q107_pgtxn"] = """PGONLY:
BEGIN;
INSERT INTO shop.load_audit VALUES ('shop.orders', TIMESTAMP '2026-04-10 00:00:00');
ROLLBACK;
"""
T["q107"] = ["q99_drop", "q99_batch", "q100_merge", "q107_fp",
             "q99_drop", "q99_batch", "q100_merge", "q107_audit",
             "q107_fp", "q107_audit", "q107_show", "q106_types"]
T["q107_pgtxn"] = ["q107_pgtxn", "q107_show"]

S["q108_drop"] = """
DROP TABLE IF EXISTS shop.order_batch;
"""
S["q108_batch"] = """
CREATE TABLE shop.order_batch AS
WITH wm AS (
  SELECT MAX(loaded_through) AS hwm
  FROM shop.load_audit
  WHERE table_name = 'shop.orders'
),
w AS (
  SELECT f.*,
         ROW_NUMBER() OVER (
           PARTITION BY f.order_id
           ORDER BY f.updated_ts DESC, f.feed_id DESC) AS rn
  FROM shop.order_feed f
  CROSS JOIN wm
  WHERE f.updated_ts >= wm.hwm - INTERVAL '1' DAY
    AND f.updated_ts <  TIMESTAMP '2026-04-10 00:00:00'
    AND f.order_id IS NOT NULL
)
SELECT order_id, customer_id, status, order_total,
       updated_ts, op
FROM w
WHERE rn = 1;
"""
S["q108_merge"] = """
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
"""
S["q108_show"] = """
SELECT order_id, status, updated_ts, deleted_ts
FROM shop.dw_orders
WHERE updated_ts >= TIMESTAMP '2026-03-31 20:00:00'
   OR deleted_ts IS NOT NULL
ORDER BY order_id;
"""
S["q108_batchshow"] = """
SELECT order_id, op, updated_ts FROM shop.order_batch ORDER BY order_id
"""
S["q108_all"] = """
SELECT order_id, customer_id, status, order_total, updated_ts, deleted_ts
FROM shop.dw_orders ORDER BY order_id
"""
S["q108_vs_src"] = """
SELECT COUNT(*) AS diffs FROM shop.orders o
FULL OUTER JOIN (SELECT * FROM shop.dw_orders WHERE deleted_ts IS NULL) t
  ON t.order_id = o.order_id
WHERE t.order_id IS NULL OR o.order_id IS NULL
   OR t.status IS DISTINCT FROM o.status
   OR t.order_total IS DISTINCT FROM o.order_total
   OR t.customer_id IS DISTINCT FROM o.customer_id
"""
S["q108_older"] = """
MERGE INTO shop.dw_orders t
USING (SELECT 5011 AS order_id, 105 AS customer_id,
              'PLACED' AS status, 610.00 AS order_total,
              TIMESTAMP '2026-04-06 13:20:00' AS updated_ts,
              'U' AS op) s
ON t.order_id = s.order_id
WHEN MATCHED AND s.op = 'U'
 AND s.updated_ts > t.updated_ts
  THEN UPDATE SET status = s.status
"""
T["q108"] = ["q108_drop", "q108_batch", "q108_batchshow", "q108_merge",
             "q107_audit", "q108_show", "q108_all", "q107_show",
             "q108_drop", "q108_batch", "q108_merge", "q107_audit",
             "q108_all", "q107_show", "q108_vs_src", "q108_older",
             "q108_show"]
