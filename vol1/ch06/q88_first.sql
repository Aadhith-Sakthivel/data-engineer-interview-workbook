-- Vol. 1, Chapter 6, Question 88 (first)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH firsts AS (
  SELECT customer_id,
         MIN(event_ts) AS first_event_ts,
         MIN(CASE WHEN event_type = 'PURCHASE'
                  THEN event_ts END) AS first_purchase_ts
  FROM shop.customer_events
  GROUP BY customer_id
)
SELECT f.customer_id,
       cp.day_seq - ce.day_seq AS days_to_purchase,
       CASE
         WHEN f.first_purchase_ts IS NULL THEN 'N'
         WHEN f.first_purchase_ts
              < f.first_event_ts + INTERVAL '30' DAY THEN 'Y'
         ELSE 'N'
       END AS converted_30d
FROM firsts f
JOIN shop.calendar ce
  ON ce.cal_date = CAST(f.first_event_ts AS DATE)
LEFT JOIN shop.calendar cp
  ON cp.cal_date = CAST(f.first_purchase_ts AS DATE)
ORDER BY f.customer_id;
