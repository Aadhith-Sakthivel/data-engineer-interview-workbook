-- Vol. 1, Chapter 6, Question 90 (cohort)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH active AS (
  SELECT DISTINCT e.customer_id, c.month_start
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
cohort AS (
  SELECT customer_id, MIN(month_start) AS cohort_month
  FROM active
  GROUP BY customer_id
),
indexed AS (
  SELECT k.cohort_month, a.customer_id,
         (EXTRACT(YEAR FROM a.month_start) * 12
            + EXTRACT(MONTH FROM a.month_start))
       - (EXTRACT(YEAR FROM k.cohort_month) * 12
            + EXTRACT(MONTH FROM k.cohort_month)) AS month_no
  FROM active a
  JOIN cohort k ON k.customer_id = a.customer_id
),
observable AS (
  SELECT k.cohort_month,
         (EXTRACT(YEAR FROM MAX(c.month_start)) * 12
            + EXTRACT(MONTH FROM MAX(c.month_start)))
       - (EXTRACT(YEAR FROM k.cohort_month) * 12
            + EXTRACT(MONTH FROM k.cohort_month)) AS max_no
  FROM (SELECT DISTINCT cohort_month FROM cohort) k
  CROSS JOIN shop.calendar c
  GROUP BY k.cohort_month
)
SELECT i.cohort_month,
       COUNT(DISTINCT CASE WHEN month_no = 0
                           THEN customer_id END) AS size,
       CASE WHEN o.max_no >= 1 THEN
         COUNT(DISTINCT CASE WHEN month_no = 1
                             THEN customer_id END) END AS m1,
       CASE WHEN o.max_no >= 2 THEN
         COUNT(DISTINCT CASE WHEN month_no = 2
                             THEN customer_id END) END AS m2,
       CASE WHEN o.max_no >= 3 THEN
         COUNT(DISTINCT CASE WHEN month_no = 3
                             THEN customer_id END) END AS m3
FROM indexed i
JOIN observable o ON o.cohort_month = i.cohort_month
GROUP BY i.cohort_month, o.max_no
ORDER BY i.cohort_month;
