Q = {}
Q["q45_select"] = """
SELECT order_id, order_total,
       ROUND(order_total
             - (SELECT AVG(order_total) FROM shop.orders), 2)
         AS vs_average
FROM shop.orders
WHERE ship_country = 'GB'
ORDER BY order_id;
"""
Q["q46_where"] = """
SELECT order_id, order_total
FROM shop.orders
WHERE order_total > (SELECT AVG(order_total)
                     FROM shop.orders)
ORDER BY order_id;
"""
Q["q46_multi"] = """
SELECT order_id
FROM shop.orders
WHERE order_total > (SELECT order_total
                     FROM shop.orders
                     WHERE ship_country = 'SG');
"""
Q["q46_empty"] = """
SELECT COUNT(*) AS n
FROM shop.orders
WHERE order_total > (SELECT order_total
                     FROM shop.orders
                     WHERE ship_country = 'FR');
"""
Q["q47_nested"] = """
SELECT AVG(COUNT(*)) AS avg_orders
FROM shop.orders
GROUP BY customer_id;
"""
Q["q47_fix"] = """
SELECT ROUND(AVG(order_count), 2) AS avg_orders,
       MAX(order_count)           AS max_orders
FROM (
  SELECT customer_id, COUNT(*) AS order_count
  FROM shop.orders
  GROUP BY customer_id
) per_customer;
"""
Q["q48_corr"] = """
SELECT c.customer_id,
       (SELECT MAX(o.order_ts)
        FROM shop.orders o
        WHERE o.customer_id = c.customer_id) AS last_order_ts
FROM shop.customers c
ORDER BY c.customer_id;
"""
Q["q48_noncorr"] = """
SELECT c.customer_id,
       (SELECT MAX(o.order_ts)
        FROM shop.orders o) AS last_order_ts
FROM shop.customers c
ORDER BY c.customer_id;
"""
Q["q49_in"] = """
SELECT order_id, customer_id
FROM shop.orders
WHERE customer_id IN (SELECT customer_id
                      FROM shop.customers
                      WHERE loyalty_tier = 'GOLD')
ORDER BY order_id;
"""
Q["q49_exists"] = """
SELECT c.customer_id, c.country_code
FROM shop.customers c
WHERE EXISTS (
        SELECT 1
        FROM shop.orders o
        WHERE o.customer_id  = c.customer_id
          AND o.status       = 'DELIVERED'
          AND o.ship_country <> c.country_code)
ORDER BY c.customer_id;
"""
Q["q49_rowin"] = """
SELECT COUNT(*) AS n
FROM shop.orders
WHERE (customer_id, ship_country) IN
      (SELECT customer_id, country_code
       FROM shop.customers);
"""
Q["q50_notin"] = """
SELECT payment_id
FROM shop.payments
WHERE order_id NOT IN (SELECT order_id
                       FROM shop.orders
                       WHERE status = 'CANCELLED')
ORDER BY payment_id;
"""
Q["q50_notexists"] = """
SELECT p.payment_id
FROM shop.payments p
WHERE NOT EXISTS (
        SELECT 1
        FROM shop.orders o
        WHERE o.order_id = p.order_id
          AND o.status   = 'CANCELLED')
ORDER BY p.payment_id;
"""
Q["q51_cte"] = """
WITH customer_spend AS (
  SELECT customer_id, SUM(order_total) AS spend
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  GROUP BY customer_id
)
SELECT customer_id, spend
FROM customer_spend
WHERE spend > (SELECT AVG(spend) FROM customer_spend)
ORDER BY spend DESC;
"""
Q["q51_avg"] = """
WITH customer_spend AS (
  SELECT customer_id, SUM(order_total) AS spend
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  GROUP BY customer_id
)
SELECT ROUND(AVG(spend), 2) AS avg_spenders
FROM customer_spend;
"""
Q["q51_allcust"] = """
WITH customer_spend AS (
  SELECT c.customer_id,
         COALESCE(SUM(o.order_total), 0) AS spend
  FROM shop.customers c
  LEFT JOIN shop.orders o
    ON  o.customer_id = c.customer_id
    AND o.status <> 'CANCELLED'
  GROUP BY c.customer_id
)
SELECT ROUND(AVG(spend), 2) AS avg_all_customers
FROM customer_spend;
"""
Q["q52_corr"] = """
SELECT o.order_id, o.customer_id, o.order_total
FROM shop.orders o
WHERE o.order_total > (SELECT AVG(o2.order_total)
                       FROM shop.orders o2
                       WHERE o2.customer_id = o.customer_id)
ORDER BY o.order_id;
"""
Q["q52_cte"] = """
WITH customer_avg AS (
  SELECT customer_id, AVG(order_total) AS avg_total
  FROM shop.orders
  GROUP BY customer_id
)
SELECT o.order_id, o.customer_id, o.order_total,
       ROUND(ca.avg_total, 2) AS customer_avg
FROM shop.orders o
JOIN customer_avg ca
  ON ca.customer_id = o.customer_id
WHERE o.order_total > ca.avg_total
ORDER BY o.order_id;
"""
Q["q52_wrongcorr"] = """
SELECT o.order_id
FROM shop.orders o
WHERE o.order_total > (SELECT AVG(o2.order_total)
                       FROM shop.orders o2
                       WHERE o2.customer_id = o2.customer_id)
ORDER BY o.order_id;
"""
Q["q53_pipeline"] = """
WITH valid_orders AS (
  SELECT order_id, customer_id,
         order_total - COALESCE(discount_amount, 0)
           AS net_amount
  FROM shop.orders
  WHERE status <> 'CANCELLED'
),
paid_by_order AS (
  SELECT order_id, SUM(amount) AS paid
  FROM shop.payments
  WHERE order_id IS NOT NULL
  GROUP BY order_id
),
customer_stats AS (
  SELECT v.customer_id,
         COUNT(*)          AS orders,
         SUM(v.net_amount) AS net_value,
         SUM(CASE WHEN p.paid IS NULL THEN 1 ELSE 0 END)
           AS unpaid_orders
  FROM valid_orders v
  LEFT JOIN paid_by_order p
    ON p.order_id = v.order_id
  GROUP BY v.customer_id
)
SELECT customer_id, orders, net_value, unpaid_orders,
       CASE
         WHEN unpaid_orders > 0 THEN 'FOLLOW_UP'
         WHEN net_value >= 1000 THEN 'HIGH_VALUE'
         ELSE 'STANDARD'
       END AS segment
FROM customer_stats
ORDER BY customer_id;
"""
Q["q54_scorecard"] = """
WITH orphan_payments AS (
  SELECT p.payment_id
  FROM shop.payments p
  WHERE NOT EXISTS (SELECT 1 FROM shop.orders o
                    WHERE o.order_id = p.order_id)
),
priced_lines AS (
  SELECT i.order_id, i.line_no, pp.price
  FROM shop.order_items i
  JOIN shop.orders o
    ON o.order_id = i.order_id
  LEFT JOIN shop.product_prices pp
    ON  pp.product_id = i.product_id
    AND CAST(o.order_ts AS DATE) >= pp.valid_from
    AND CAST(o.order_ts AS DATE) <  pp.valid_to
),
unpriced_lines AS (
  SELECT order_id, line_no
  FROM priced_lines
  WHERE price IS NULL
),
multi_priced_lines AS (
  SELECT order_id, line_no
  FROM priced_lines
  GROUP BY order_id, line_no
  HAVING COUNT(*) > 1
)
SELECT 'orphan_payments' AS check_name,
       COUNT(*)          AS failures
FROM orphan_payments
UNION ALL
SELECT 'unpriced_lines', COUNT(*) FROM unpriced_lines
UNION ALL
SELECT 'multi_priced_lines', COUNT(*) FROM multi_priced_lines
ORDER BY check_name;
"""
Q["q55_broken"] = """
SELECT COUNT(*) AS new_payments
FROM shop.payments p
WHERE p.paid_ts > (SELECT a.loaded_through
                   FROM shop.load_audit a
                   WHERE a.table_name = 'shop.payments');
"""
Q["q55_multi"] = """
SELECT COUNT(*) AS new_orders
FROM shop.orders o
WHERE o.order_ts > (SELECT a.loaded_through
                    FROM shop.load_audit a
                    WHERE a.table_name = 'shop.orders');
"""
Q["q55_fix_orders"] = """
SELECT o.order_id, o.order_ts
FROM shop.orders o
WHERE o.order_ts > (SELECT MAX(a.loaded_through)
                    FROM shop.load_audit a
                    WHERE a.table_name = 'shop.orders')
ORDER BY o.order_id;
"""
Q["q55_watermark"] = """
SELECT MAX(a.loaded_through) AS watermark
FROM shop.load_audit a
WHERE a.table_name = 'shop.payments';
"""
Q["q55_fix_payments"] = """
SELECT COUNT(*) AS new_payments
FROM shop.payments p
WHERE p.paid_ts > COALESCE(
        (SELECT MAX(a.loaded_through)
         FROM shop.load_audit a
         WHERE a.table_name = 'shop.payments'),
        TIMESTAMP '1900-01-01 00:00:00');
"""
Q["q56_forward"] = """
WITH a AS (SELECT x FROM b),
     b AS (SELECT 1 AS x)
SELECT x FROM a;
"""
Q["q56_chain"] = """
WITH b AS (SELECT 1 AS x),
     a AS (SELECT x + 1 AS y FROM b)
SELECT a.y, b.x FROM a CROSS JOIN b;
"""
Q["q58_scalar_lookup"] = """
SELECT i.order_id, i.line_no,
       (SELECT pp.price
        FROM shop.product_prices pp
        WHERE pp.product_id = i.product_id) AS price
FROM shop.order_items i
ORDER BY i.order_id, i.line_no;
"""
Q["q58_join_lookup"] = """
SELECT COUNT(*) AS rows_out
FROM shop.order_items i
JOIN shop.product_prices pp
  ON pp.product_id = i.product_id;
"""
Q["q46_max"] = """
SELECT order_id
FROM shop.orders
WHERE order_total > (SELECT MAX(order_total)
                     FROM shop.orders
                     WHERE ship_country = 'SG')
ORDER BY order_id;
"""
Q["x45_sum"] = """
SELECT SUM(order_total) AS total, COUNT(*) AS n,
       ROUND(AVG(order_total), 2) AS avg_total
FROM shop.orders;
"""
Q["x51_order_avg"] = """
SELECT ROUND(AVG(order_total), 2) AS avg_order
FROM shop.orders
WHERE status <> 'CANCELLED';
"""
Q["x53_rawjoin"] = """
WITH valid_orders AS (
  SELECT order_id, customer_id
  FROM shop.orders
  WHERE status <> 'CANCELLED'
)
SELECT v.customer_id, COUNT(*) AS orders
FROM valid_orders v
LEFT JOIN shop.payments p
  ON p.order_id = v.order_id
WHERE v.customer_id = 101
GROUP BY v.customer_id;
"""
