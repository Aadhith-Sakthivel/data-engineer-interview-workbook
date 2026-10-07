# Chapter 18 steps. S = named SQL steps; T = tests (each test
# starts from a fresh load of shop_ch18.sql over shop_ch01..06).
# Prefixes: "PG:...|SPARK:..." engine variants; "SPARKONLY:";
# "PGONLY:".
S = {}
T = {}

# Q213 grain
S["q213_fanout"] = """
SELECT COUNT(*) AS joined_rows,
       SUM(o.order_total) AS summed_order_total
FROM shop.orders o
JOIN mart.fact_order_line f ON f.order_id = o.order_id;
"""
S["q213_right"] = """
SELECT COUNT(*) AS orders,
       SUM(order_total) AS order_revenue
FROM shop.orders
WHERE order_id IN (SELECT order_id FROM mart.fact_order_line);
"""
S["q213_graintest"] = """
SELECT order_id, line_no, COUNT(*) AS copies
FROM mart.fact_order_line
GROUP BY order_id, line_no
HAVING COUNT(*) > 1;
"""
T["q213"] = ["q213_fanout", "q213_right", "q213_graintest"]

# Q214 star query
S["q214_star"] = """
SELECT c.country_code, p.category,
       SUM(f.quantity) AS units,
       SUM(f.line_amount) AS revenue
FROM mart.fact_order_line f
JOIN mart.dim_customer c ON c.customer_sk = f.customer_sk
JOIN mart.dim_product  p ON p.product_sk  = f.product_sk
GROUP BY c.country_code, p.category
ORDER BY c.country_code, p.category;
"""
T["q214"] = ["q214_star"]

# Q216 surrogate keys for new members
S["q216_newkeys"] = """
SELECT n.product_id,
       m.max_sk + ROW_NUMBER() OVER (ORDER BY n.product_id)
         AS new_product_sk
FROM (SELECT DISTINCT s.product_id
      FROM mart.order_line_stg s
      WHERE NOT EXISTS (SELECT 1 FROM mart.dim_product d
                        WHERE d.product_id = s.product_id)) n
CROSS JOIN (SELECT COALESCE(MAX(product_sk), 0) AS max_sk
            FROM mart.dim_product) m;
"""
T["q216"] = ["q216_newkeys"]

# Q217 fact types
S["q217_semi"] = """
SELECT product_sk,
       SUM(on_hand) AS summed_over_days,
       SUM(CASE WHEN date_key = 20260331 THEN on_hand END)
         AS closing_on_hand,
       CAST(AVG(on_hand) AS DECIMAL(6,2)) AS avg_on_hand
FROM mart.fact_inventory_daily
GROUP BY product_sk
ORDER BY product_sk;
"""
S["q217_accum"] = """PG:
SELECT order_id,
       CASE WHEN delivered_date IS NOT NULL THEN 'DELIVERED'
            WHEN shipped_date   IS NOT NULL THEN 'SHIPPED'
            WHEN paid_date      IS NOT NULL THEN 'PAID'
            ELSE 'PLACED' END AS stage,
       shipped_date - placed_date AS days_to_ship
FROM mart.fact_order_fulfillment
ORDER BY order_id;
|SPARK:
SELECT order_id,
       CASE WHEN delivered_date IS NOT NULL THEN 'DELIVERED'
            WHEN shipped_date   IS NOT NULL THEN 'SHIPPED'
            WHEN paid_date      IS NOT NULL THEN 'PAID'
            ELSE 'PLACED' END AS stage,
       datediff(shipped_date, placed_date) AS days_to_ship
FROM mart.fact_order_fulfillment
ORDER BY order_id;
"""
T["q217"] = ["q217_semi", "q217_accum"]

# Q218 conformed dimensions, drill-across
S["q218_wrong"] = """
SELECT f.product_sk, SUM(f.quantity) AS units_sold
FROM mart.fact_order_line f
JOIN mart.fact_inventory_daily i
  ON i.product_sk = f.product_sk
GROUP BY f.product_sk
ORDER BY f.product_sk;
"""
S["q218_drill"] = """
WITH sales AS (
  SELECT p.product_id, SUM(f.quantity) AS units_sold
  FROM mart.fact_order_line f
  JOIN mart.dim_date d    ON d.date_key = f.date_key
  JOIN mart.dim_product p ON p.product_sk = f.product_sk
  WHERE d.month_start = DATE '2026-03-01'
  GROUP BY p.product_id),
stock AS (
  SELECT p.product_id, SUM(i.on_hand) AS closing_stock
  FROM mart.fact_inventory_daily i
  JOIN mart.dim_product p ON p.product_sk = i.product_sk
  WHERE i.date_key = 20260331
  GROUP BY p.product_id)
SELECT COALESCE(s.product_id, k.product_id) AS product_id,
       s.units_sold, k.closing_stock
FROM sales s
FULL OUTER JOIN stock k ON k.product_id = s.product_id
ORDER BY 1;
"""
T["q218"] = ["q218_wrong", "q218_drill"]

# Q219 SCD validity
S["q219_gaps"] = """
SELECT customer_id, customer_sk, valid_to, next_from
FROM (SELECT customer_id, customer_sk, valid_to,
             LEAD(valid_from) OVER (PARTITION BY customer_id
                                    ORDER BY valid_from)
               AS next_from
      FROM mart.dim_customer) v
WHERE next_from IS NOT NULL AND next_from <> valid_to;
"""
S["q219_current"] = """
SELECT customer_id,
       SUM(CASE WHEN is_current = 'Y' THEN 1 ELSE 0 END)
         AS current_rows
FROM mart.dim_customer
GROUP BY customer_id
HAVING SUM(CASE WHEN is_current = 'Y' THEN 1 ELSE 0 END) <> 1;
"""
S["q219_probe"] = """
SELECT p.customer_id, p.probe_ts,
       c.customer_sk, c.loyalty_tier
FROM mart.probe_ts p
LEFT JOIN mart.dim_customer c
  ON c.customer_id = p.customer_id
 AND p.probe_ts >= c.valid_from
 AND p.probe_ts <  c.valid_to
ORDER BY p.customer_id, p.probe_ts;
"""
S["q219_between"] = """
SELECT p.probe_ts, COUNT(c.customer_sk) AS matches
FROM mart.probe_ts p
LEFT JOIN mart.dim_customer c
  ON c.customer_id = p.customer_id
 AND p.probe_ts BETWEEN c.valid_from AND c.valid_to
WHERE p.customer_id = 105
GROUP BY p.probe_ts
ORDER BY p.probe_ts;
"""
T["q219"] = ["q219_gaps", "q219_current", "q219_probe",
             "q219_between"]

# Q220 as-of vs current
S["q220_orders"] = """
SELECT f.order_id,
       COALESCE(asof.loyalty_tier, 'NONE') AS tier_at_order,
       COALESCE(cur.loyalty_tier, 'NONE')  AS tier_now
FROM mart.fact_order_line f
JOIN mart.dim_customer asof
  ON asof.customer_sk = f.customer_sk
JOIN mart.dim_customer cur
  ON cur.customer_id = asof.customer_id
 AND cur.is_current = 'Y'
WHERE f.line_no = 1
ORDER BY f.order_id;
"""
S["q220_totals"] = """
SELECT 'at order' AS basis,
       COALESCE(c.loyalty_tier, 'NONE') AS tier,
       SUM(f.line_amount) AS revenue
FROM mart.fact_order_line f
JOIN mart.dim_customer c ON c.customer_sk = f.customer_sk
GROUP BY COALESCE(c.loyalty_tier, 'NONE')
UNION ALL
SELECT 'current', COALESCE(cur.loyalty_tier, 'NONE'),
       SUM(f.line_amount)
FROM mart.fact_order_line f
JOIN mart.dim_customer v ON v.customer_sk = f.customer_sk
JOIN mart.dim_customer cur
  ON cur.customer_id = v.customer_id AND cur.is_current = 'Y'
GROUP BY COALESCE(cur.loyalty_tier, 'NONE')
ORDER BY 1, 2;
"""
T["q220"] = ["q220_orders", "q220_totals"]

# Q221 late-arriving data, unknown members
S["q221_lookup"] = """
SELECT s.order_id, s.line_no,
       COALESCE(c.customer_sk, -1) AS customer_sk,
       COALESCE(p.product_sk, -1)  AS product_sk
FROM mart.order_line_stg s
LEFT JOIN mart.dim_customer c
  ON c.customer_id = s.customer_id
 AND s.order_ts >= c.valid_from
 AND s.order_ts <  c.valid_to
LEFT JOIN mart.dim_product p
  ON p.product_id = s.product_id
 AND CAST(s.order_ts AS DATE) >= p.valid_from
 AND CAST(s.order_ts AS DATE) <  p.valid_to
ORDER BY s.order_id, s.line_no;
"""
S["q221_current_wrong"] = """
SELECT s.order_id, c.customer_sk, c.loyalty_tier
FROM mart.order_line_stg s
JOIN mart.dim_customer c
  ON c.customer_id = s.customer_id AND c.is_current = 'Y'
ORDER BY s.order_id;
"""
T["q221"] = ["q221_lookup", "q221_current_wrong"]

# Q222 bridge
S["q222_naive"] = """
SELECT b.promo_code, SUM(o.order_total) AS revenue
FROM mart.bridge_order_promo b
JOIN shop.orders o ON o.order_id = b.order_id
GROUP BY b.promo_code
ORDER BY b.promo_code;
"""
S["q222_weighted"] = """
SELECT b.promo_code,
       CAST(SUM(o.order_total * b.weight) AS DECIMAL(12,2))
         AS allocated_revenue
FROM mart.bridge_order_promo b
JOIN shop.orders o ON o.order_id = b.order_id
GROUP BY b.promo_code
ORDER BY b.promo_code;
"""
S["q222_check"] = """
SELECT
  (SELECT CAST(SUM(o.order_total * b.weight) AS DECIMAL(12,2))
   FROM mart.bridge_order_promo b
   JOIN shop.orders o ON o.order_id = b.order_id)
     AS allocated_total,
  (SELECT SUM(order_total) FROM shop.orders
   WHERE order_id IN (SELECT order_id
                      FROM mart.bridge_order_promo))
     AS promo_orders_total,
  (SELECT COUNT(*) FROM (
     SELECT order_id FROM mart.bridge_order_promo
     GROUP BY order_id
     HAVING ABS(SUM(weight) - 1) > 0.0001) w)
     AS bad_weight_orders;
"""
T["q222"] = ["q222_naive", "q222_weighted", "q222_check"]

# Q223 junk dimension
S["q223_junk"] = """
SELECT ROW_NUMBER() OVER (ORDER BY p.flag, d.flag, c.flag)
         AS order_flags_sk,
       p.flag AS has_promo, d.flag AS has_discount,
       c.flag AS is_cancelled
FROM (SELECT 'N' AS flag UNION ALL SELECT 'Y') p
CROSS JOIN (SELECT 'N' AS flag UNION ALL SELECT 'Y') d
CROSS JOIN (SELECT 'N' AS flag UNION ALL SELECT 'Y') c
ORDER BY order_flags_sk;
"""
S["q223_observed"] = """
SELECT has_promo, has_discount, is_cancelled,
       COUNT(*) AS orders
FROM (SELECT CASE WHEN promo_code IS NULL
                  THEN 'N' ELSE 'Y' END AS has_promo,
             CASE WHEN discount_amount > 0
                  THEN 'Y' ELSE 'N' END AS has_discount,
             CASE WHEN status = 'CANCELLED'
                  THEN 'Y' ELSE 'N' END AS is_cancelled
      FROM shop.orders) f
GROUP BY has_promo, has_discount, is_cancelled
ORDER BY has_promo, has_discount, is_cancelled;
"""
T["q223"] = ["q223_junk", "q223_observed"]

# Q224 semi-structured events
S["q224_extract"] = """PG:
SELECT event_id,
       CAST(payload::jsonb ->> 'v' AS INT) AS v,
       payload::jsonb ->> 'sku' AS sku,
       CAST(payload::jsonb ->> 'qty' AS INT) AS qty,
       CASE WHEN payload::jsonb ->> 'qty' IS NULL
            THEN 'missing qty' END AS issue
FROM mart.events_raw
WHERE event_type = 'add_to_cart'
ORDER BY event_id;
|SPARK:
SELECT event_id,
       CAST(get_json_object(payload, '$.v') AS INT) AS v,
       get_json_object(payload, '$.sku') AS sku,
       CAST(get_json_object(payload, '$.qty') AS INT) AS qty,
       CASE WHEN get_json_object(payload, '$.qty') IS NULL
            THEN 'missing qty' END AS issue
FROM mart.events_raw
WHERE event_type = 'add_to_cart'
ORDER BY event_id;
"""
T["q224"] = ["q224_extract"]

# Q225 data vault (DDL runs on both engines; hash key load)
S["q225_ddl"] = """
CREATE TABLE mart.hub_customer (
  customer_hk    VARCHAR(32),
  customer_id    INT,
  load_ts        TIMESTAMP,
  record_source  VARCHAR(20)
);
"""
S["q225_ddl2"] = """
CREATE TABLE mart.sat_customer_tier (
  customer_hk    VARCHAR(32),
  load_ts        TIMESTAMP,
  loyalty_tier   VARCHAR(10),
  record_source  VARCHAR(20)
);
"""
S["q225_ddl3"] = """
CREATE TABLE mart.link_order_customer (
  order_customer_hk  VARCHAR(32),
  order_hk           VARCHAR(32),
  customer_hk        VARCHAR(32),
  load_ts            TIMESTAMP,
  record_source      VARCHAR(20)
);
"""
S["q225_hash"] = """
SELECT customer_id,
       md5(CONCAT(customer_id, '')) AS customer_hk
FROM shop.customers
WHERE customer_id IN (101, 102)
ORDER BY customer_id;
"""
T["q225"] = ["q225_ddl", "q225_ddl2", "q225_ddl3", "q225_hash"]

# Q226 capstone
S["q226_asof"] = """
SELECT d.month_start, p.category,
       SUM(f.line_amount) AS revenue
FROM mart.fact_order_line f
JOIN mart.dim_date d    ON d.date_key = f.date_key
JOIN mart.dim_product p ON p.product_sk = f.product_sk
GROUP BY d.month_start, p.category
ORDER BY d.month_start, p.category;
"""
S["q226_current"] = """
SELECT d.month_start, cur.category,
       SUM(f.line_amount) AS revenue
FROM mart.fact_order_line f
JOIN mart.dim_date d    ON d.date_key = f.date_key
JOIN mart.dim_product v ON v.product_sk = f.product_sk
JOIN mart.dim_product cur
  ON cur.product_id = v.product_id AND cur.is_current = 'Y'
GROUP BY d.month_start, cur.category
ORDER BY d.month_start, cur.category;
"""
S["q226_recon"] = """
SELECT (SELECT COUNT(*) FROM shop.order_items)
         AS source_lines,
       (SELECT COUNT(*) FROM mart.fact_order_line)
         AS fact_lines,
       (SELECT COUNT(*) FROM mart.fact_order_line f
        WHERE f.customer_sk = -1 OR f.product_sk = -1)
         AS unknown_refs;
"""
T["q226"] = ["q226_asof", "q226_current", "q226_recon"]
