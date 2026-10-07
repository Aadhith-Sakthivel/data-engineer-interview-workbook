-- Vol. 1, Chapter 7, Question 93 (validate then cast)
-- Dialect: ANSI SQL + regexp_like. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4 (Spark: Delta Lake tables).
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
