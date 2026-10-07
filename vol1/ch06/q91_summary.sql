-- Vol. 1, Chapter 6, Question 91 (summary)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH days AS (
  SELECT DISTINCT e.customer_id, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
gaps AS (
  SELECT customer_id, day_seq,
         day_seq - LAG(day_seq) OVER (PARTITION BY customer_id
                                      ORDER BY day_seq) AS gap
  FROM days
),
per_customer AS (
  SELECT customer_id,
         MAX(day_seq) AS last_seq,
         SUM(CASE WHEN gap > 30 THEN 1 ELSE 0 END)
           AS reactivations
  FROM gaps
  GROUP BY customer_id
),
as_of AS (
  SELECT day_seq AS as_of_seq
  FROM shop.calendar
  WHERE cal_date = DATE '2026-04-10'
),
status AS (
  SELECT CASE
           WHEN p.customer_id IS NULL          THEN 'NEVER_ACTIVE'
           WHEN a.as_of_seq - p.last_seq > 30 THEN 'CHURNED'
           WHEN p.reactivations > 0            THEN 'REACTIVATED'
           ELSE 'ACTIVE'
         END AS status
  FROM shop.customers cu
  CROSS JOIN as_of a
  LEFT JOIN per_customer p ON p.customer_id = cu.customer_id
)
SELECT SUM(CASE WHEN status = 'ACTIVE' THEN 1 ELSE 0 END)
         AS active,
       SUM(CASE WHEN status = 'REACTIVATED' THEN 1 ELSE 0 END)
         AS reactivated,
       SUM(CASE WHEN status = 'CHURNED' THEN 1 ELSE 0 END)
         AS churned,
       SUM(CASE WHEN status = 'NEVER_ACTIVE' THEN 1 ELSE 0 END)
         AS never_active
FROM status;
