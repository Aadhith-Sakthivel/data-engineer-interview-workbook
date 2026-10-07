-- Vol. 1, Chapter 7, Question 99 (hash comparison)
-- Dialect: Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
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
