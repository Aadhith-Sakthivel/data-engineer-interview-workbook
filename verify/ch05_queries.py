Q = {}
Q["q59_group"] = """
SELECT customer_id, SUM(order_total) AS customer_total
FROM shop.orders
GROUP BY customer_id
ORDER BY customer_id;
"""
Q["q59_window"] = """
SELECT order_id, customer_id, order_total,
       SUM(order_total) OVER (PARTITION BY customer_id)
         AS customer_total
FROM shop.orders
WHERE customer_id IN (101, 102)
ORDER BY customer_id, order_id;
"""
Q["q60_multi"] = """
SELECT *
FROM (
  SELECT order_id, ship_country AS ctry,
         SUM(order_total) OVER (PARTITION BY customer_id)
           AS cust_total,
         SUM(order_total) OVER (PARTITION BY ship_country)
           AS ctry_total,
         SUM(order_total) OVER () AS grand_total
  FROM shop.orders
) w
WHERE order_id IN (5001, 5007, 5012)
ORDER BY order_id;
"""
Q["q60_wrongfilter"] = """
SELECT order_id,
       SUM(order_total) OVER () AS grand_total
FROM shop.orders
WHERE order_id IN (5001, 5007, 5012)
ORDER BY order_id;
"""
Q["q61_wrong"] = """
SELECT order_id, order_total
FROM shop.orders
WHERE order_total >
      AVG(order_total) OVER (PARTITION BY customer_id);
"""
Q["q61_fix"] = """
WITH w AS (
  SELECT order_id, customer_id, order_total,
         AVG(order_total) OVER (PARTITION BY customer_id)
           AS customer_avg
  FROM shop.orders
)
SELECT order_id, customer_id, order_total,
       ROUND(customer_avg, 2) AS customer_avg
FROM w
WHERE order_total > customer_avg
ORDER BY order_id;
"""
Q["q62_flag"] = """
SELECT *
FROM (
  SELECT payment_id, order_id, amount,
         COUNT(*) OVER (PARTITION BY order_id)
           AS payments_for_order
  FROM shop.payments
) p
WHERE payments_for_order > 1
ORDER BY payment_id;
"""
Q["q62_nullpart"] = """
SELECT payment_id,
       COUNT(*) OVER (PARTITION BY order_id) AS n
FROM shop.payments
WHERE payment_id IN (7008, 7009)
ORDER BY payment_id;
"""
Q["q63_rank"] = """
SELECT order_id, discount_amount,
       ROW_NUMBER() OVER (ORDER BY discount_amount DESC,
                                   order_id) AS row_num,
       RANK()       OVER (ORDER BY discount_amount DESC)
         AS rnk,
       DENSE_RANK() OVER (ORDER BY discount_amount DESC)
         AS dense_rnk
FROM shop.orders
WHERE discount_amount IS NOT NULL
ORDER BY row_num;
"""
Q["q64_top1"] = """
WITH ranked AS (
  SELECT order_id, customer_id, order_total,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY order_total DESC,
                                     order_id) AS rn
  FROM shop.orders
)
SELECT customer_id, order_id, order_total
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
"""
Q["q65_rownum"] = """
WITH ranked AS (
  SELECT order_id, ship_country, discount_amount,
         ROW_NUMBER() OVER (PARTITION BY ship_country
                            ORDER BY discount_amount DESC,
                                     order_id) AS rn
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT ship_country, order_id, discount_amount
FROM ranked
WHERE rn = 1
ORDER BY ship_country, order_id;
"""
Q["q65_rank"] = """
WITH ranked AS (
  SELECT order_id, ship_country, discount_amount,
         RANK() OVER (PARTITION BY ship_country
                      ORDER BY discount_amount DESC) AS rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT ship_country, order_id, discount_amount
FROM ranked
WHERE rnk = 1
ORDER BY ship_country, order_id;
"""
Q["q66_rank3"] = """
WITH ranked AS (
  SELECT order_id, discount_amount,
         RANK() OVER (ORDER BY discount_amount DESC) AS rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT order_id, discount_amount
FROM ranked
WHERE rnk = 3;
"""
Q["q66_dense3"] = """
WITH ranked AS (
  SELECT order_id, discount_amount,
         DENSE_RANK() OVER (ORDER BY discount_amount DESC)
           AS dense_rnk
  FROM shop.orders
  WHERE discount_amount IS NOT NULL
)
SELECT order_id, discount_amount
FROM ranked
WHERE dense_rnk = 3;
"""
Q["q67_lag"] = """
SELECT customer_id, order_id, order_total,
       LAG(order_total) OVER (PARTITION BY customer_id
                              ORDER BY order_ts, order_id)
         AS prev_total
FROM shop.orders
WHERE customer_id IN (101, 103, 104)
ORDER BY customer_id, order_ts, order_id;
"""
Q["q67_nopart"] = """
SELECT customer_id, order_id,
       LAG(order_total) OVER (ORDER BY order_ts, order_id)
         AS prev_total
FROM shop.orders
WHERE customer_id IN (101, 103, 104)
ORDER BY order_ts, order_id;
"""
Q["q68_change"] = """
WITH seq AS (
  SELECT customer_id, order_id, order_total,
         LAG(order_total) OVER (PARTITION BY customer_id
                                ORDER BY order_ts, order_id)
           AS prev_total
  FROM shop.orders
  WHERE status <> 'CANCELLED'
)
SELECT customer_id, order_id, order_total, prev_total,
       order_total - prev_total AS change,
       CASE
         WHEN prev_total IS NULL        THEN 'FIRST'
         WHEN order_total > prev_total THEN 'UP'
         WHEN order_total < prev_total THEN 'DOWN'
         ELSE 'SAME'
       END AS direction
FROM seq
ORDER BY customer_id, order_id;
"""
Q["q68_default0"] = """
SELECT order_id,
       order_total - LAG(order_total, 1, 0)
         OVER (PARTITION BY customer_id
               ORDER BY order_ts, order_id) AS change
FROM shop.orders
WHERE order_id = 5001;
"""
Q["q69_within"] = """
WITH seq AS (
  SELECT customer_id, order_id, order_ts,
         LAG(order_ts) OVER (PARTITION BY customer_id
                             ORDER BY order_ts, order_id)
           AS prev_ts,
         LEAD(order_id) OVER (PARTITION BY customer_id
                              ORDER BY order_ts, order_id)
           AS next_order
  FROM shop.orders
)
SELECT customer_id, order_id, next_order,
       CASE
         WHEN prev_ts IS NULL THEN NULL
         WHEN order_ts < prev_ts + INTERVAL '21' DAY
           THEN 'Y' ELSE 'N'
       END AS within_21_days
FROM seq
WHERE customer_id IN (101, 102, 108)
ORDER BY customer_id, order_ts, order_id;
"""
Q["q69_days_pg"] = "PG:SELECT order_id, CAST(order_ts AS DATE) - CAST(LAG(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts, order_id) AS DATE) AS days FROM shop.orders WHERE customer_id = 102 ORDER BY order_id|SPARK:SELECT order_id, DATEDIFF(CAST(order_ts AS DATE), CAST(LAG(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts, order_id) AS DATE)) AS days FROM shop.orders WHERE customer_id = 102 ORDER BY order_id"
Q["q70_downgrade"] = """
WITH lvl AS (
  SELECT change_id, customer_id, loyalty_tier,
         changed_ts,
         CASE loyalty_tier
           WHEN 'BRONZE' THEN 1
           WHEN 'SILVER' THEN 2
           WHEN 'GOLD'   THEN 3
         END AS tier_level
  FROM shop.customer_changes
),
seq AS (
  SELECT change_id, customer_id, loyalty_tier,
         tier_level,
         LAG(loyalty_tier) OVER w AS prev_tier,
         LAG(tier_level)   OVER w AS prev_level
  FROM lvl
  WINDOW w AS (PARTITION BY customer_id
               ORDER BY changed_ts, change_id)
)
SELECT customer_id, change_id, prev_tier, loyalty_tier
FROM seq
WHERE tier_level < prev_level
ORDER BY customer_id, change_id;
"""
Q["q70_removed"] = """
WITH lvl AS (
  SELECT change_id, customer_id, loyalty_tier,
         changed_ts,
         CASE loyalty_tier
           WHEN 'BRONZE' THEN 1
           WHEN 'SILVER' THEN 2
           WHEN 'GOLD'   THEN 3
           ELSE 0
         END AS tier_level
  FROM shop.customer_changes
),
seq AS (
  SELECT change_id, customer_id, tier_level,
         LAG(tier_level) OVER (PARTITION BY customer_id
                               ORDER BY changed_ts, change_id)
           AS prev_level
  FROM lvl
)
SELECT customer_id, change_id
FROM seq
WHERE tier_level < prev_level
ORDER BY customer_id, change_id;
"""
Q["q71_running"] = """
SELECT customer_id, order_id, order_total,
       SUM(order_total) OVER (
         PARTITION BY customer_id
         ORDER BY order_ts, order_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_spend,
       COUNT(*) OVER (
         PARTITION BY customer_id
         ORDER BY order_ts, order_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS order_no
FROM shop.orders
WHERE status <> 'CANCELLED'
  AND customer_id IN (101, 102, 105)
ORDER BY customer_id, order_ts, order_id;
"""
Q["q72_default"] = """
SELECT *
FROM (
  SELECT order_id, line_no, quantity,
         SUM(quantity) OVER (ORDER BY order_id)
           AS default_frame,
         SUM(quantity) OVER (
           ORDER BY order_id, line_no
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS rows_frame
  FROM shop.order_items
) r
WHERE order_id <= 5003
ORDER BY order_id, line_no;
"""
Q["q72_noorder"] = """
SELECT order_id, line_no,
       SUM(quantity) OVER () AS no_order_by
FROM shop.order_items
WHERE order_id = 5001
ORDER BY line_no;
"""
Q["q72_lastvalue"] = """
SELECT *
FROM (
  SELECT order_id, line_no,
         LAST_VALUE(line_no) OVER (
           PARTITION BY order_id ORDER BY line_no)
           AS last_default,
         LAST_VALUE(line_no) OVER (
           PARTITION BY order_id ORDER BY line_no
           ROWS BETWEEN UNBOUNDED PRECEDING
                    AND UNBOUNDED FOLLOWING)
           AS last_full
  FROM shop.order_items
) r
WHERE order_id = 5001
ORDER BY line_no;
"""
Q["q73_moving"] = """
SELECT ship_country AS ctry, stat_date, orders_placed,
       ROUND(AVG(orders_placed) OVER (
         PARTITION BY ship_country
         ORDER BY stat_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1)
         AS avg_3_rows,
       COUNT(*) OVER (
         PARTITION BY ship_country
         ORDER BY stat_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
         AS rows_used
FROM shop.daily_order_stats
ORDER BY ship_country, stat_date;
"""
Q["q74_dedup"] = """
WITH ranked AS (
  SELECT change_id, customer_id, loyalty_tier, changed_ts,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY changed_ts DESC,
                                     change_id DESC) AS rn
  FROM shop.customer_changes
)
SELECT customer_id, loyalty_tier, changed_ts, change_id
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
"""
Q["q74_check"] = """
WITH latest AS (
  SELECT customer_id, loyalty_tier,
         ROW_NUMBER() OVER (PARTITION BY customer_id
                            ORDER BY changed_ts DESC,
                                     change_id DESC) AS rn
  FROM shop.customer_changes
)
SELECT COUNT(*) AS mismatches
FROM latest l
JOIN shop.customers c
  ON c.customer_id = l.customer_id
WHERE l.rn = 1
  AND l.loyalty_tier IS DISTINCT FROM c.loyalty_tier;
"""
Q["q74_maxjoin"] = """
SELECT COUNT(*) AS rows_out
FROM shop.customer_changes ch
JOIN (SELECT customer_id, MAX(changed_ts) AS max_ts
      FROM shop.customer_changes
      GROUP BY customer_id) m
  ON  m.customer_id = ch.customer_id
  AND m.max_ts      = ch.changed_ts;
"""
Q["q75_share"] = """
WITH spend AS (
  SELECT o.customer_id, c.country_code,
         SUM(o.order_total) AS spend
  FROM shop.orders o
  JOIN shop.customers c
    ON c.customer_id = o.customer_id
  WHERE o.status <> 'CANCELLED'
  GROUP BY o.customer_id, c.country_code
)
SELECT customer_id, country_code AS ctry, spend,
       ROUND(100.0 * spend / SUM(spend) OVER (), 2)
         AS pct_total,
       ROUND(100.0 * spend
             / SUM(spend) OVER (PARTITION BY country_code), 2)
         AS pct_country
FROM spend
ORDER BY spend DESC;
"""
Q["q75_nested"] = """
SELECT ship_country,
       SUM(order_total) AS revenue,
       ROUND(100.0 * SUM(order_total)
             / SUM(SUM(order_total)) OVER (), 2) AS pct
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
ORDER BY revenue DESC;
"""
Q["q75_roundsum"] = """
WITH spend AS (
  SELECT customer_id, SUM(order_total) AS spend
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  GROUP BY customer_id
),
pct AS (
  SELECT ROUND(100.0 * spend / SUM(spend) OVER (), 1) AS p
  FROM spend
)
SELECT SUM(p) AS sum_of_rounded FROM pct;
"""
Q["q76_capstone"] = """
WITH seq AS (
  SELECT customer_id, order_id, order_total,
         ROW_NUMBER()     OVER w_desc AS recency,
         LAG(order_total) OVER w_asc  AS prev_total,
         SUM(order_total) OVER (
           PARTITION BY customer_id
           ORDER BY order_ts, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ) AS running_spend,
         DENSE_RANK() OVER (PARTITION BY customer_id
                            ORDER BY order_total DESC)
           AS value_rank
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  WINDOW w_asc  AS (PARTITION BY customer_id
                    ORDER BY order_ts, order_id),
         w_desc AS (PARTITION BY customer_id
                    ORDER BY order_ts DESC, order_id DESC)
)
SELECT customer_id AS cust, order_id AS latest,
       order_total AS total, prev_total AS prev,
       order_total - prev_total AS change,
       running_spend AS lifetime, value_rank AS vrank
FROM seq
WHERE recency = 1
ORDER BY customer_id;
"""
