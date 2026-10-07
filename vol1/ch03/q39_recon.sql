-- Vol. 1, Chapter 3, Question 39 (recon)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT *
FROM (
  SELECT COALESCE(s.order_id, t.order_id) AS order_id,
         COALESCE(s.line_no,  t.line_no)  AS line_no,
         s.quantity AS src_qty,
         t.quantity AS tgt_qty,
         CASE
           WHEN t.order_id IS NULL THEN 'SOURCE_ONLY'
           WHEN s.order_id IS NULL THEN 'TARGET_ONLY'
           WHEN s.product_id IS DISTINCT FROM t.product_id
             OR s.quantity   IS DISTINCT FROM t.quantity
             THEN 'MISMATCH'
           ELSE 'MATCH'
         END AS recon_status
  FROM shop.order_items s
  FULL OUTER JOIN shop.order_items_tgt t
    ON  t.order_id = s.order_id
    AND t.line_no  = s.line_no
) r
WHERE recon_status <> 'MATCH'
ORDER BY order_id, line_no;
