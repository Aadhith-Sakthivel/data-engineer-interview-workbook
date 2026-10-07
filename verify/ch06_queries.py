Q = {}
Q["q77_pivot"] = """
SELECT c.month_start,
       COUNT(*) AS orders,
       SUM(CASE WHEN o.status = 'PLACED'    THEN 1 ELSE 0 END)
         AS placed,
       SUM(CASE WHEN o.status = 'SHIPPED'   THEN 1 ELSE 0 END)
         AS shipped,
       SUM(CASE WHEN o.status = 'DELIVERED' THEN 1 ELSE 0 END)
         AS deliv,
       SUM(CASE WHEN o.status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS cancel,
       SUM(CASE WHEN o.status NOT IN ('PLACED', 'SHIPPED',
                                      'DELIVERED', 'CANCELLED')
                  OR o.status IS NULL
                THEN 1 ELSE 0 END) AS other
FROM shop.orders o
JOIN shop.calendar c
  ON c.cal_date = CAST(o.order_ts AS DATE)
GROUP BY c.month_start
ORDER BY c.month_start;
"""
Q["q78_wrong"] = """
SELECT COUNT(*) * 100.0 / COUNT(*) AS card_share
FROM shop.payments
WHERE method = 'CARD';
"""
Q["q78_share"] = """
WITH months AS (
  SELECT DISTINCT month_start FROM shop.calendar
),
paid AS (
  SELECT c.month_start,
         SUM(CASE WHEN p.method = 'CARD'
                  THEN p.amount ELSE 0 END) AS card_amount,
         SUM(p.amount)                      AS all_amount
  FROM shop.payments p
  JOIN shop.calendar c
    ON c.cal_date = CAST(p.paid_ts AS DATE)
  GROUP BY c.month_start
)
SELECT m.month_start,
       ROUND(100.0 * pd.card_amount
             / NULLIF(pd.all_amount, 0), 2) AS card_pct
FROM months m
LEFT JOIN paid pd ON pd.month_start = m.month_start
ORDER BY m.month_start;
"""
Q["q79_gaps"] = """
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
gaps AS (
  SELECT customer_id, cal_date,
         LAG(cal_date) OVER w AS prev_date,
         day_seq - LAG(day_seq) OVER w AS gap_days
  FROM active_days
  WINDOW w AS (PARTITION BY customer_id ORDER BY day_seq)
)
SELECT customer_id, prev_date, cal_date, gap_days
FROM gaps
WHERE gap_days > 14
ORDER BY customer_id, cal_date;
"""
Q["q80_steps"] = """
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
)
SELECT cal_date, day_seq,
       ROW_NUMBER() OVER (ORDER BY day_seq) AS rn,
       day_seq - ROW_NUMBER() OVER (ORDER BY day_seq)
         AS island_key
FROM active_days
WHERE customer_id = 101
ORDER BY day_seq;
"""
Q["q80_islands"] = """
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
keyed AS (
  SELECT customer_id, cal_date,
         day_seq - ROW_NUMBER() OVER (
           PARTITION BY customer_id ORDER BY day_seq)
           AS island_key
  FROM active_days
)
SELECT customer_id,
       MIN(cal_date) AS start_date,
       MAX(cal_date) AS end_date,
       COUNT(*)      AS days
FROM keyed
WHERE customer_id IN (101, 102)
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
"""
Q["q81_longest"] = """
WITH active_days AS (
  SELECT DISTINCT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
islands AS (
  SELECT customer_id,
         MIN(cal_date) AS start_date,
         COUNT(*)      AS days
  FROM (
    SELECT customer_id, cal_date,
           day_seq - ROW_NUMBER() OVER (
             PARTITION BY customer_id ORDER BY day_seq)
             AS island_key
    FROM active_days
  ) k
  GROUP BY customer_id, island_key
),
ranked AS (
  SELECT customer_id, start_date, days,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY days DESC,
                                     start_date) AS rn
  FROM islands
)
SELECT customer_id, days AS longest_streak, start_date
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
"""
Q["q81_nodistinct"] = """
WITH event_days AS (
  SELECT e.customer_id, c.cal_date, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
),
keyed AS (
  SELECT customer_id,
         day_seq - ROW_NUMBER() OVER (
           PARTITION BY customer_id ORDER BY day_seq)
           AS island_key
  FROM event_days
)
SELECT customer_id, MAX(n) AS longest_streak
FROM (SELECT customer_id, island_key, COUNT(*) AS n
      FROM keyed
      GROUP BY customer_id, island_key) i
WHERE customer_id = 101
GROUP BY customer_id;
"""
Q["q82_next"] = """
WITH seq AS (
  SELECT customer_id, event_id, event_type,
         LEAD(event_type) OVER (PARTITION BY customer_id
                                ORDER BY event_ts, event_id)
           AS next_type
  FROM shop.customer_events
)
SELECT customer_id, event_id AS cart_event
FROM seq
WHERE event_type = 'CART'
  AND next_type  = 'PURCHASE'
ORDER BY customer_id;
"""
Q["q82_eventually"] = """
SELECT c.customer_id, c.event_id AS cart_event
FROM shop.customer_events c
WHERE c.event_type = 'CART'
  AND EXISTS (
        SELECT 1
        FROM shop.customer_events p
        WHERE p.customer_id = c.customer_id
          AND p.event_type  = 'PURCHASE'
          AND p.event_ts   >= c.event_ts
          AND p.event_ts    < c.event_ts + INTERVAL '1' HOUR
          AND p.event_id   <> c.event_id)
ORDER BY c.customer_id;
"""
Q["q83_sessions"] = """
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
),
flagged AS (
  SELECT customer_id, event_id, event_ts,
         CASE
           WHEN prev_ts IS NULL THEN 1
           WHEN event_ts > prev_ts + INTERVAL '30' MINUTE
             THEN 1
           ELSE 0
         END AS new_session
  FROM seq
)
SELECT event_id, event_ts, new_session,
       SUM(new_session) OVER (
         PARTITION BY customer_id
         ORDER BY event_ts, event_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS session_no
FROM flagged
WHERE customer_id = 101
ORDER BY event_ts, event_id;
"""
Q["q84_metrics"] = """
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
),
sessioned AS (
  SELECT customer_id, event_id, event_ts,
         SUM(CASE
               WHEN prev_ts IS NULL THEN 1
               WHEN event_ts > prev_ts + INTERVAL '30' MINUTE
                 THEN 1
               ELSE 0
             END) OVER (
           PARTITION BY customer_id
           ORDER BY event_ts, event_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS session_no
  FROM seq
)
SELECT session_no,
       MIN(event_ts) AS started_at,
       MAX(event_ts) AS ended_at,
       COUNT(*)      AS events
FROM sessioned
WHERE customer_id = 101
GROUP BY customer_id, session_no
ORDER BY customer_id, session_no;
"""
Q["q84_count_all"] = """
WITH seq AS (
  SELECT customer_id, event_id, event_ts,
         LAG(event_ts) OVER (PARTITION BY customer_id
                             ORDER BY event_ts, event_id)
           AS prev_ts
  FROM shop.customer_events
)
SELECT COUNT(*) AS sessions
FROM seq
WHERE prev_ts IS NULL
   OR event_ts > prev_ts + INTERVAL '30' MINUTE;
"""
Q["q84_duration"] = "PG:SELECT EXTRACT(EPOCH FROM TIMESTAMP '2026-03-02 09:40:00' - TIMESTAMP '2026-03-02 09:00:00') / 60 AS minutes|SPARK:SELECT TIMESTAMPDIFF(MINUTE, TIMESTAMP '2026-03-02 09:00:00', TIMESTAMP '2026-03-02 09:40:00') AS minutes"
Q["q85_spine"] = """
SELECT c.cal_date,
       COUNT(o.order_id)                AS orders,
       COALESCE(SUM(o.order_total), 0.00) AS revenue
FROM shop.calendar c
LEFT JOIN shop.orders o
  ON CAST(o.order_ts AS DATE) = c.cal_date
WHERE c.cal_date BETWEEN DATE '2026-03-01'
                     AND DATE '2026-03-07'
GROUP BY c.cal_date
ORDER BY c.cal_date;
"""
Q["q85_countstar"] = """
SELECT c.cal_date, COUNT(*) AS orders
FROM shop.calendar c
LEFT JOIN shop.orders o
  ON CAST(o.order_ts AS DATE) = c.cal_date
WHERE c.cal_date = DATE '2026-03-02'
GROUP BY c.cal_date;
"""
Q["q85_nospine"] = """
SELECT CAST(order_ts AS DATE) AS order_date, COUNT(*) AS orders
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-03-08 00:00:00'
GROUP BY CAST(order_ts AS DATE)
ORDER BY order_date;
"""
Q["q86_missing"] = """
WITH expected AS (
  SELECT k.country_code, c.cal_date
  FROM (SELECT DISTINCT country_code
        FROM shop.customers) k
  CROSS JOIN shop.calendar c
  WHERE c.cal_date BETWEEN DATE '2026-04-01'
                       AND DATE '2026-04-05'
)
SELECT e.country_code,
       COUNT(*)        AS missing_days,
       MIN(e.cal_date) AS first_missing
FROM expected e
LEFT JOIN shop.daily_order_stats s
  ON  s.ship_country = e.country_code
  AND s.stat_date    = e.cal_date
WHERE s.stat_date IS NULL
GROUP BY e.country_code
ORDER BY e.country_code;
"""
Q["q86_dupes"] = """
SELECT ship_country, stat_date, COUNT(*) AS n
FROM shop.daily_order_stats
GROUP BY ship_country, stat_date
HAVING COUNT(*) > 1;
"""
Q["q87_mom"] = """
WITH months AS (
  SELECT DISTINCT month_start FROM shop.calendar
),
revenue AS (
  SELECT c.month_start, SUM(o.order_total) AS revenue
  FROM shop.orders o
  JOIN shop.calendar c
    ON c.cal_date = CAST(o.order_ts AS DATE)
  WHERE o.status <> 'CANCELLED'
  GROUP BY c.month_start
),
series AS (
  SELECT m.month_start,
         COALESCE(r.revenue, 0.00) AS revenue
  FROM months m
  LEFT JOIN revenue r ON r.month_start = m.month_start
)
SELECT month_start, revenue,
       LAG(revenue) OVER (ORDER BY month_start) AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue)
                        OVER (ORDER BY month_start))
             / NULLIF(LAG(revenue)
                        OVER (ORDER BY month_start), 0), 2)
         AS pct_change
FROM series
ORDER BY month_start;
"""
Q["q87_nospine"] = """
WITH revenue AS (
  SELECT c.month_start, SUM(o.order_total) AS revenue
  FROM shop.orders o
  JOIN shop.calendar c
    ON c.cal_date = CAST(o.order_ts AS DATE)
  WHERE o.status <> 'CANCELLED'
  GROUP BY c.month_start
)
SELECT month_start, revenue,
       LAG(revenue) OVER (ORDER BY month_start) AS prev_revenue
FROM revenue
ORDER BY month_start;
"""
Q["q88_first"] = """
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
"""
Q["q89_median"] = """
SELECT
  PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY order_total)
    AS median_cont,
  PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY order_total)
    AS median_disc,
  PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY order_total)
    AS p90_cont,
  ROUND(AVG(order_total), 2) AS mean_total
FROM shop.orders
WHERE status <> 'CANCELLED';
"""
Q["q89_bycountry"] = """
SELECT ship_country,
       COUNT(*) AS orders,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY order_total)
         AS median_total
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q89_approx"] = "SPARKONLY:SELECT percentile_approx(order_total, 0.5) AS approx_median FROM shop.orders WHERE status <> 'CANCELLED'"
Q["q90_cohort"] = """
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
"""
Q["q91_lifecycle"] = """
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
)
SELECT cu.customer_id,
       a.as_of_seq - p.last_seq AS days_since_last,
       p.reactivations,
       CASE
         WHEN p.customer_id IS NULL          THEN 'NEVER_ACTIVE'
         WHEN a.as_of_seq - p.last_seq > 30 THEN 'CHURNED'
         WHEN p.reactivations > 0            THEN 'REACTIVATED'
         ELSE 'ACTIVE'
       END AS status
FROM shop.customers cu
CROSS JOIN as_of a
LEFT JOIN per_customer p
  ON p.customer_id = cu.customer_id
ORDER BY cu.customer_id;
"""
Q["q91_summary"] = """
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
"""
Q["q92_capstone"] = """
WITH march_days AS (
  SELECT DISTINCT e.customer_id, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
  WHERE c.month_start = DATE '2026-03-01'
),
streaks AS (
  SELECT customer_id, COUNT(*) AS len
  FROM (
    SELECT customer_id,
           day_seq - ROW_NUMBER() OVER (
             PARTITION BY customer_id ORDER BY day_seq)
             AS island_key
    FROM march_days
  ) k
  GROUP BY customer_id, island_key
),
stats AS (
  SELECT customer_id,
         COUNT(*)     AS active_days,
         MAX(day_seq) AS last_seq
  FROM march_days
  GROUP BY customer_id
),
longest AS (
  SELECT customer_id, MAX(len) AS longest_streak
  FROM streaks
  GROUP BY customer_id
),
month_end AS (
  SELECT MAX(day_seq) AS end_seq
  FROM shop.calendar
  WHERE month_start = DATE '2026-03-01'
),
baseline AS (
  SELECT PERCENTILE_CONT(0.5)
           WITHIN GROUP (ORDER BY active_days) AS median_days
  FROM stats
)
SELECT s.customer_id, s.active_days, l.longest_streak,
       m.end_seq - s.last_seq AS days_idle,
       CASE
         WHEN m.end_seq - s.last_seq > 14     THEN 'AT_RISK'
         WHEN s.active_days > b.median_days  THEN 'ENGAGED'
         WHEN s.active_days < b.median_days  THEN 'LOW'
         ELSE 'TYPICAL'
       END AS segment
FROM stats s
JOIN longest l ON l.customer_id = s.customer_id
CROSS JOIN month_end m
CROSS JOIN baseline b
ORDER BY s.customer_id;
"""
Q["q92_median"] = """
WITH march_days AS (
  SELECT DISTINCT e.customer_id, c.day_seq
  FROM shop.customer_events e
  JOIN shop.calendar c
    ON c.cal_date = CAST(e.event_ts AS DATE)
  WHERE c.month_start = DATE '2026-03-01'
)
SELECT PERCENTILE_CONT(0.5)
         WITHIN GROUP (ORDER BY active_days) AS median_days
FROM (SELECT customer_id, COUNT(*) AS active_days
      FROM march_days GROUP BY customer_id) s;
"""
