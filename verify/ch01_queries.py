# Every query printed in Chapter 1, keyed by an id used in the manuscript.
Q = {}

Q["q01_wrong"] = """
SELECT order_id,
       order_total - COALESCE(discount_amount, 0) AS net_amount
FROM shop.orders
WHERE net_amount > 500;
"""
Q["q01_fix"] = """
SELECT order_id,
       order_total - COALESCE(discount_amount, 0) AS net_amount
FROM shop.orders
WHERE order_total - COALESCE(discount_amount, 0) > 500
ORDER BY net_amount DESC;
"""

Q["q02_wrong"] = """
SELECT order_id, ship_country, status
FROM shop.orders
WHERE ship_country = 'IN' OR ship_country = 'SG'
  AND status = 'SHIPPED'
ORDER BY order_id;
"""
Q["q02_fix"] = """
SELECT order_id, ship_country, status
FROM shop.orders
WHERE ship_country IN ('IN', 'SG')
  AND status = 'SHIPPED'
ORDER BY order_id;
"""

Q["q03_eq_null"] = """
SELECT customer_id FROM shop.customers
WHERE loyalty_tier = NULL;
"""
Q["q03_wrong"] = """
SELECT customer_id, loyalty_tier
FROM shop.customers
WHERE loyalty_tier <> 'GOLD'
ORDER BY customer_id;
"""
Q["q03_fix_or"] = """
SELECT customer_id, loyalty_tier
FROM shop.customers
WHERE loyalty_tier <> 'GOLD' OR loyalty_tier IS NULL
ORDER BY customer_id;
"""
Q["q03_fix_distinct"] = """
SELECT customer_id, loyalty_tier
FROM shop.customers
WHERE loyalty_tier IS DISTINCT FROM 'GOLD'
ORDER BY customer_id;
"""

Q["q04_wrong"] = """
SELECT order_id, order_total, discount_amount,
       order_total - discount_amount AS net_amount
FROM shop.orders
WHERE ship_country = 'SG'
ORDER BY order_id;
"""
Q["q04_fix"] = """
SELECT order_id, order_total, discount_amount,
       order_total - COALESCE(discount_amount, 0) AS net_amount
FROM shop.orders
WHERE ship_country = 'SG'
ORDER BY order_id;
"""

Q["q05_wrong"] = """
SELECT order_id, order_total,
       CASE
         WHEN order_total >= 100  THEN 'MEDIUM'
         WHEN order_total >= 1000 THEN 'LARGE'
         ELSE 'SMALL'
       END AS size_band
FROM shop.orders
WHERE order_id IN (5001, 5003, 5005, 5009)
ORDER BY order_id;
"""
Q["q05_fix"] = """
SELECT order_id, order_total,
       CASE
         WHEN order_total >= 1000 THEN 'LARGE'
         WHEN order_total >= 100  THEN 'MEDIUM'
         WHEN order_total >= 0    THEN 'SMALL'
         ELSE 'INVALID'
       END AS size_band
FROM shop.orders
WHERE order_id IN (5001, 5003, 5005, 5009)
ORDER BY order_id;
"""

Q["q06_wrong"] = """
SELECT ship_country,
       orders_cancelled / orders_placed AS cancel_rate
FROM shop.daily_country_stats
WHERE ship_country <> 'AE';
"""
Q["q06_divzero"] = """
SELECT ship_country,
       orders_cancelled / orders_placed AS cancel_rate
FROM shop.daily_country_stats;
"""
Q["q06_fix"] = """
SELECT ship_country,
       ROUND(
         CAST(orders_cancelled AS DECIMAL(12,4))
           / NULLIF(orders_placed, 0),
         4) AS cancel_rate
FROM shop.daily_country_stats
ORDER BY ship_country;
"""

Q["q07_wrong"] = """
SELECT order_id, discount_amount
FROM shop.orders
ORDER BY discount_amount DESC
LIMIT 2;
"""
Q["q07_fix"] = """
SELECT order_id, discount_amount
FROM shop.orders
ORDER BY discount_amount DESC NULLS LAST, order_id
LIMIT 2;
"""

Q["q08_distinct"] = """
SELECT DISTINCT loyalty_tier
FROM shop.customers
ORDER BY loyalty_tier;
"""
Q["q08_count"] = """
SELECT COUNT(DISTINCT loyalty_tier) AS tier_count
FROM shop.customers;
"""

Q["q09_inspect"] = """
SELECT customer_id,
       middle_name,
       middle_name IS NULL AS is_null,
       LENGTH(middle_name) AS len
FROM shop.customer_names_stg
ORDER BY customer_id;
"""
Q["q09_fix"] = """
SELECT customer_id,
       NULLIF(TRIM(middle_name), '') AS middle_name
FROM shop.customer_names_stg
ORDER BY customer_id;
"""

Q["q10_wrong"] = """
SELECT order_id, status_code,
       CASE status_code
         WHEN 'P' THEN 'PLACED'
         WHEN 'S' THEN 'SHIPPED'
         WHEN 'D' THEN 'DELIVERED'
         WHEN 'X' THEN 'CANCELLED'
       END AS status
FROM shop.legacy_status_feed
ORDER BY order_id;
"""
Q["q10_fix"] = """
SELECT order_id, status_code,
       CASE UPPER(TRIM(status_code))
         WHEN 'P' THEN 'PLACED'
         WHEN 'S' THEN 'SHIPPED'
         WHEN 'D' THEN 'DELIVERED'
         WHEN 'X' THEN 'CANCELLED'
         ELSE 'UNMAPPED'
       END AS status
FROM shop.legacy_status_feed
ORDER BY order_id;
"""
Q["q10_dq"] = """
SELECT order_id, status_code
FROM shop.legacy_status_feed
WHERE status_code IS NULL
   OR UPPER(TRIM(status_code)) NOT IN ('P', 'S', 'D', 'X')
ORDER BY order_id;
"""

Q["q12_wrong"] = """
SELECT order_id, order_ts
FROM shop.orders
WHERE order_ts BETWEEN '2026-03-01' AND '2026-03-31'
ORDER BY order_id;
"""
Q["q12_fix"] = """
SELECT order_id, order_ts
FROM shop.orders
WHERE order_ts >= TIMESTAMP '2026-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2026-04-01 00:00:00'
ORDER BY order_id;
"""

Q["q13_wrong"] = """
SELECT order_id, promo_code
FROM shop.orders
WHERE promo_code LIKE '%_%'
ORDER BY order_id;
"""
Q["q13_fix"] = """
SELECT order_id, promo_code
FROM shop.orders
WHERE promo_code LIKE '%!_%' ESCAPE '!'
ORDER BY order_id;
"""

Q["q14_union"] = """
SELECT ship_country FROM shop.orders WHERE status = 'SHIPPED'
UNION
SELECT ship_country FROM shop.orders WHERE status = 'CANCELLED'
ORDER BY ship_country;
"""
Q["q14_union_all"] = """
SELECT ship_country FROM shop.orders WHERE status = 'SHIPPED'
UNION ALL
SELECT ship_country FROM shop.orders WHERE status = 'CANCELLED'
ORDER BY ship_country;
"""
