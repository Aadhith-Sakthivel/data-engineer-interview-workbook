Q = {}
Q["q15_wrong"] = """
SELECT ship_country, status, COUNT(*) AS orders
FROM shop.orders
GROUP BY ship_country;
"""
Q["q15_fix"] = """
SELECT ship_country, status, COUNT(*) AS orders
FROM shop.orders
GROUP BY ship_country, status
ORDER BY ship_country, status;
"""
Q["q16_counts"] = """
SELECT COUNT(*)                     AS all_rows,
       COUNT(email)                 AS with_email,
       COUNT(loyalty_tier)          AS with_tier,
       COUNT(*) - COUNT(loyalty_tier) AS missing_tier,
       COUNT(DISTINCT loyalty_tier) AS distinct_tiers
FROM shop.customers;
"""
Q["q16_profile"] = """
SELECT country_code,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(loyalty_tier) / COUNT(*), 1)
         AS pct_with_tier
FROM shop.customers
GROUP BY country_code
ORDER BY country_code;
"""
Q["q17_avg"] = """
SELECT ROUND(AVG(discount_amount), 2) AS avg_recorded,
       ROUND(SUM(discount_amount) / COUNT(*), 2)
         AS avg_all_orders,
       COUNT(discount_amount) AS with_value
FROM shop.orders;
"""
Q["q17_group"] = """
SELECT ship_country,
       COUNT(*)             AS orders,
       SUM(discount_amount) AS total_discount
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q17_fix"] = """
SELECT ship_country,
       COUNT(*) AS orders,
       COALESCE(SUM(discount_amount), 0) AS total_discount
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q18_wrong_where"] = """
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE SUM(order_total) > 1000
GROUP BY ship_country;
"""
Q["q18_wrong_having"] = """
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
GROUP BY ship_country
HAVING status <> 'CANCELLED' AND SUM(order_total) > 1000;
"""
Q["q18_fix"] = """
SELECT ship_country, SUM(order_total) AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY ship_country
HAVING SUM(order_total) > 1000
ORDER BY revenue DESC;
"""
Q["q19_case"] = """
SELECT ship_country,
       COUNT(*) AS total,
       SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END)
         AS delivered,
       SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS cancelled,
       SUM(CASE WHEN status = 'CANCELLED'
                THEN order_total ELSE 0 END) AS cancelled_value
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q19_filter"] = """
SELECT ship_country,
       COUNT(*) FILTER (WHERE status = 'CANCELLED') AS cancelled
FROM shop.orders
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q19_count_else0"] = """
SELECT COUNT(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS wrong_cancelled
FROM shop.orders;
"""
Q["q20_wrong"] = """
SELECT ship_country,
       ROUND(AVG(CAST(orders_cancelled AS DECIMAL(12,4))
                 / NULLIF(orders_placed, 0)), 4) AS avg_daily_rate
FROM shop.daily_order_stats
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q20_fix"] = """
SELECT ship_country,
       SUM(orders_cancelled) AS cancelled,
       SUM(orders_placed)    AS placed,
       ROUND(CAST(SUM(orders_cancelled) AS DECIMAL(12,4))
             / NULLIF(SUM(orders_placed), 0), 4) AS cancel_rate
FROM shop.daily_order_stats
GROUP BY ship_country
ORDER BY ship_country;
"""
Q["q21_month"] = """
SELECT EXTRACT(YEAR FROM order_ts)  AS order_year,
       EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*)                     AS orders,
       SUM(order_total)             AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY EXTRACT(YEAR FROM order_ts),
         EXTRACT(MONTH FROM order_ts)
ORDER BY order_year, order_month;
"""
Q["q21_trunc"] = """
SELECT DATE_TRUNC('MONTH', order_ts) AS order_month,
       SUM(order_total)              AS revenue
FROM shop.orders
WHERE status <> 'CANCELLED'
GROUP BY DATE_TRUNC('MONTH', order_ts)
ORDER BY order_month;
"""
Q["q21_monthonly"] = """
SELECT EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*) AS orders
FROM shop.orders
GROUP BY EXTRACT(MONTH FROM order_ts)
ORDER BY order_month;
"""
Q["q21_alias"] = """
SELECT EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*) AS orders
FROM shop.orders
GROUP BY order_month
ORDER BY order_month;
"""
Q["q21_ordinal"] = """
SELECT EXTRACT(MONTH FROM order_ts) AS order_month,
       COUNT(*) AS orders
FROM shop.orders
GROUP BY 1
ORDER BY 1;
"""
Q["q22_rollup"] = """
SELECT ship_country, status,
       SUM(order_total) AS revenue,
       GROUPING(ship_country) AS g_country,
       GROUPING(status)       AS g_status
FROM shop.orders
WHERE ship_country IN ('SG', 'GB')
GROUP BY ROLLUP (ship_country, status)
ORDER BY GROUPING(ship_country), ship_country,
         GROUPING(status), status;
"""
Q["q22_label"] = """
SELECT CASE WHEN GROUPING(ship_country) = 1
            THEN 'ALL' ELSE ship_country END AS country,
       CASE WHEN GROUPING(status) = 1
            THEN 'ALL' ELSE status END       AS status_label,
       SUM(order_total)       AS revenue,
       GROUPING(ship_country) AS g_country,
       GROUPING(status)       AS g_status
FROM shop.orders
WHERE ship_country IN ('SG', 'GB')
GROUP BY ROLLUP (ship_country, status)
ORDER BY g_country, country, g_status, status_label;
"""
Q["q22_nullkey"] = """
SELECT loyalty_tier, COUNT(*) AS customers,
       GROUPING(loyalty_tier) AS is_total
FROM shop.customers
GROUP BY ROLLUP (loyalty_tier)
ORDER BY GROUPING(loyalty_tier), loyalty_tier;
"""
Q["q23_daily"] = """
SELECT CAST(order_ts AS DATE)       AS order_date,
       COUNT(DISTINCT customer_id)  AS daily_customers
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
GROUP BY CAST(order_ts AS DATE)
ORDER BY order_date;
"""
Q["q23_sum_daily"] = """
SELECT SUM(daily_customers) AS summed_daily
FROM (
  SELECT CAST(order_ts AS DATE)      AS order_date,
         COUNT(DISTINCT customer_id) AS daily_customers
  FROM shop.orders
  WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
    AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
  GROUP BY CAST(order_ts AS DATE)
) d;
"""
Q["q23_true"] = """
SELECT COUNT(DISTINCT customer_id) AS monthly_customers
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00';
"""
Q["q24_empty"] = """
SELECT COUNT(*) AS n, SUM(order_total) AS s,
       AVG(order_total) AS a, MAX(order_total) AS m
FROM shop.orders
WHERE ship_country = 'FR';
"""
Q["q24_empty_grouped"] = """
SELECT ship_country, COUNT(*) AS n
FROM shop.orders
WHERE ship_country = 'FR'
GROUP BY ship_country;
"""
Q["q25_strdate"] = """
SELECT MAX(d) AS max_text,
       MAX(CAST(d AS DATE)) AS max_date
FROM (
  SELECT '2026-09-01' AS d UNION ALL
  SELECT '2026-10-01' UNION ALL
  SELECT '2026-9-15'
) t;
"""
Q["q27_float"] = "PG:SELECT SUM(x) AS s FROM (SELECT CAST(0.1 AS DOUBLE PRECISION) AS x UNION ALL SELECT CAST(0.2 AS DOUBLE PRECISION) UNION ALL SELECT CAST(0.3 AS DOUBLE PRECISION)) t|SPARK:SELECT SUM(x) AS s FROM (SELECT CAST(0.1 AS DOUBLE) AS x UNION ALL SELECT CAST(0.2 AS DOUBLE) UNION ALL SELECT CAST(0.3 AS DOUBLE)) t"
Q["q27_decimal"] = """
SELECT SUM(x) AS s
FROM (
  SELECT CAST(0.1 AS DECIMAL(10,2)) AS x UNION ALL
  SELECT CAST(0.2 AS DECIMAL(10,2)) UNION ALL
  SELECT CAST(0.3 AS DECIMAL(10,2))
) t;
"""
Q["q28_multi"] = """
SELECT COUNT(DISTINCT customer_id, ship_country) AS pairs
FROM shop.orders;
"""
Q["q28_portable"] = """
SELECT COUNT(*) AS pairs
FROM (
  SELECT DISTINCT customer_id, ship_country
  FROM shop.orders
) p;
"""
Q["q28_nulls_multi"] = """
SELECT COUNT(DISTINCT customer_id, promo_code) AS pairs
FROM shop.orders;
"""
Q["q28_nulls_portable"] = """
SELECT COUNT(*) AS pairs
FROM (
  SELECT DISTINCT customer_id, promo_code
  FROM shop.orders
) p;
"""
