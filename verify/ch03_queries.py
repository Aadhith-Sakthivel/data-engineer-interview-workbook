Q = {}
# Q29 INNER JOIN and a NULL key
Q["q29_inner"] = """
SELECT COUNT(*)      AS rows_joined,
       SUM(p.amount) AS amount_joined
FROM shop.payments p
JOIN shop.orders o
  ON o.order_id = p.order_id;
"""
Q["q29_all"] = """
SELECT COUNT(*) AS payments, SUM(amount) AS amount
FROM shop.payments;
"""
Q["q29_left"] = """
SELECT COALESCE(o.ship_country, 'UNALLOCATED') AS country,
       SUM(p.amount) AS cash_received
FROM shop.payments p
LEFT JOIN shop.orders o
  ON o.order_id = p.order_id
GROUP BY COALESCE(o.ship_country, 'UNALLOCATED')
ORDER BY country;
"""
# Q30 one-to-many grain
Q["q30_wrong"] = """
SELECT COUNT(*) AS gold_customers
FROM shop.customers c
JOIN shop.orders o
  ON o.customer_id = c.customer_id
WHERE c.loyalty_tier = 'GOLD';
"""
Q["q30_fix"] = """
SELECT COUNT(DISTINCT c.customer_id) AS gold_customers,
       COUNT(*)                      AS gold_orders
FROM shop.customers c
JOIN shop.orders o
  ON o.customer_id = c.customer_id
WHERE c.loyalty_tier = 'GOLD';
"""
# Q31 LEFT JOIN filter trap
Q["q31_wrong"] = """
SELECT c.customer_id, COUNT(o.order_id) AS delivered
FROM shop.customers c
LEFT JOIN shop.orders o
  ON o.customer_id = c.customer_id
WHERE o.status = 'DELIVERED'
GROUP BY c.customer_id
ORDER BY c.customer_id;
"""
Q["q31_fix"] = """
SELECT c.customer_id, COUNT(o.order_id) AS delivered
FROM shop.customers c
LEFT JOIN shop.orders o
  ON  o.customer_id = c.customer_id
  AND o.status = 'DELIVERED'
GROUP BY c.customer_id
ORDER BY c.customer_id;
"""
# Q32 anti join
Q["q32_notin"] = """
SELECT order_id
FROM shop.orders
WHERE order_id NOT IN (SELECT order_id FROM shop.payments)
ORDER BY order_id;
"""
Q["q32_notexists"] = """
SELECT o.order_id, o.status
FROM shop.orders o
WHERE NOT EXISTS (
        SELECT 1
        FROM shop.payments p
        WHERE p.order_id = o.order_id)
ORDER BY o.order_id;
"""
Q["q32_leftnull"] = """
SELECT o.order_id, o.status
FROM shop.orders o
LEFT JOIN shop.payments p
  ON p.order_id = o.order_id
WHERE p.payment_id IS NULL
ORDER BY o.order_id;
"""
# Q33 semi join
Q["q33_join"] = """
SELECT c.customer_id, c.full_name
FROM shop.customers c
JOIN shop.orders o   ON o.customer_id = c.customer_id
JOIN shop.payments p ON p.order_id = o.order_id
WHERE p.method = 'CARD'
ORDER BY c.customer_id;
"""
Q["q33_exists"] = """
SELECT c.customer_id, c.full_name
FROM shop.customers c
WHERE EXISTS (
        SELECT 1
        FROM shop.orders o
        JOIN shop.payments p ON p.order_id = o.order_id
        WHERE o.customer_id = c.customer_id
          AND p.method = 'CARD')
ORDER BY c.customer_id;
"""
# Q34 self join
Q["q34_wrong"] = """
SELECT o1.customer_id, o1.order_id AS first_order,
       o2.order_id AS repeat_order
FROM shop.orders o1
JOIN shop.orders o2
  ON  o2.customer_id = o1.customer_id
  AND o2.order_ts < o1.order_ts + INTERVAL '21' DAY
ORDER BY o1.customer_id, first_order, repeat_order;
"""
Q["q34_fix"] = """
SELECT o1.customer_id, o1.order_id AS first_order,
       o2.order_id AS repeat_order
FROM shop.orders o1
JOIN shop.orders o2
  ON  o2.customer_id = o1.customer_id
  AND o2.order_ts >  o1.order_ts
  AND o2.order_ts <  o1.order_ts + INTERVAL '21' DAY
ORDER BY o1.customer_id, first_order;
"""
# Q35 fan-out
Q["q35_wrong"] = """
SELECT o.order_id,
       SUM(p.amount)   AS paid,
       SUM(i.quantity) AS units
FROM shop.orders o
JOIN shop.payments p    ON p.order_id = o.order_id
JOIN shop.order_items i ON i.order_id = o.order_id
GROUP BY o.order_id
ORDER BY o.order_id;
"""
Q["q35_fix"] = """
WITH paid AS (
  SELECT order_id, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY order_id
),
units AS (
  SELECT order_id, SUM(quantity) AS units
  FROM shop.order_items
  GROUP BY order_id
)
SELECT o.order_id, pd.paid, u.units
FROM shop.orders o
LEFT JOIN paid  pd ON pd.order_id = o.order_id
LEFT JOIN units u  ON u.order_id  = o.order_id
WHERE o.order_id IN (5001, 5005, 5008, 5011)
ORDER BY o.order_id;
"""
Q["q35_rows"] = """
SELECT o.order_id, COUNT(*) AS joined_rows
FROM shop.orders o
JOIN shop.payments p    ON p.order_id = o.order_id
JOIN shop.order_items i ON i.order_id = o.order_id
GROUP BY o.order_id
ORDER BY o.order_id;
"""
# Q36 composite key
Q["q36_wrong"] = """
SELECT COUNT(*) AS compared,
       SUM(CASE WHEN s.quantity IS DISTINCT FROM t.quantity
                THEN 1 ELSE 0 END) AS mismatches
FROM shop.order_items s
JOIN shop.order_items_tgt t
  ON t.order_id = s.order_id;
"""
Q["q36_fix"] = """
SELECT COUNT(*) AS compared,
       SUM(CASE WHEN s.quantity IS DISTINCT FROM t.quantity
                THEN 1 ELSE 0 END) AS mismatches
FROM shop.order_items s
JOIN shop.order_items_tgt t
  ON  t.order_id = s.order_id
  AND t.line_no  = s.line_no;
"""
Q["q36_keycheck"] = """
SELECT order_id, line_no, COUNT(*) AS n
FROM shop.order_items
GROUP BY order_id, line_no
HAVING COUNT(*) > 1;
"""
# Q37 FULL OUTER JOIN of two aggregates
Q["q37_full"] = """
WITH o AS (
  SELECT CAST(order_ts AS DATE) AS d, COUNT(*) AS orders
  FROM shop.orders
  GROUP BY CAST(order_ts AS DATE)
),
p AS (
  SELECT CAST(paid_ts AS DATE) AS d, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY CAST(paid_ts AS DATE)
)
SELECT COALESCE(o.d, p.d)     AS activity_date,
       COALESCE(o.orders, 0) AS orders,
       COALESCE(p.paid, 0)   AS paid
FROM o
FULL OUTER JOIN p ON p.d = o.d
WHERE COALESCE(o.d, p.d) < DATE '2026-03-09'
ORDER BY activity_date;
"""
Q["q37_leftonly"] = """
WITH o AS (
  SELECT CAST(order_ts AS DATE) AS d, COUNT(*) AS orders
  FROM shop.orders
  GROUP BY CAST(order_ts AS DATE)
),
p AS (
  SELECT CAST(paid_ts AS DATE) AS d, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY CAST(paid_ts AS DATE)
)
SELECT SUM(p.paid) AS paid_left_join
FROM o
LEFT JOIN p ON p.d = o.d;
"""
Q["q37_where_side"] = """
WITH o AS (
  SELECT CAST(order_ts AS DATE) AS d, COUNT(*) AS orders
  FROM shop.orders
  GROUP BY CAST(order_ts AS DATE)
),
p AS (
  SELECT CAST(paid_ts AS DATE) AS d, SUM(amount) AS paid
  FROM shop.payments
  GROUP BY CAST(paid_ts AS DATE)
)
SELECT COUNT(*) AS rows_kept
FROM o
FULL OUTER JOIN p ON p.d = o.d
WHERE o.d < DATE '2026-03-09';
"""
# Q38 effective-dated join
Q["q38_wrong"] = """
SELECT i.order_id, i.line_no, pp.price
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE)
      BETWEEN pp.valid_from AND pp.valid_to
WHERE i.product_id = 'P2'
ORDER BY i.order_id, pp.price;
"""
Q["q38_fix"] = """
SELECT i.order_id, i.line_no, i.quantity, pp.price,
       i.quantity * pp.price AS line_value
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE) >= pp.valid_from
  AND CAST(o.order_ts AS DATE) <  pp.valid_to
WHERE i.product_id = 'P2'
ORDER BY i.order_id;
"""
# Q39 reconciliation
Q["q39_recon"] = """
SELECT *
FROM (
  SELECT COALESCE(s.order_id, t.order_id) AS order_id,
         COALESCE(s.line_no,  t.line_no)  AS line_no,
         s.quantity AS src_qty,
         t.quantity AS tgt_qty,
         CASE
           WHEN t.order_id IS NULL THEN 'SOURCE_ONLY'
           WHEN s.order_id IS NULL THEN 'TARGET_ONLY'
           WHEN s.product_id IS DISTINCT FROM t.product_id
             OR s.quantity   IS DISTINCT FROM t.quantity
             THEN 'MISMATCH'
           ELSE 'MATCH'
         END AS recon_status
  FROM shop.order_items s
  FULL OUTER JOIN shop.order_items_tgt t
    ON  t.order_id = s.order_id
    AND t.line_no  = s.line_no
) r
WHERE recon_status <> 'MATCH'
ORDER BY order_id, line_no;
"""
Q["q39_neq"] = """
SELECT COUNT(*) AS mismatches_with_neq
FROM shop.order_items s
JOIN shop.order_items_tgt t
  ON  t.order_id = s.order_id
  AND t.line_no  = s.line_no
WHERE s.quantity <> t.quantity;
"""
# Q40 capstone
Q["q40_report"] = """
SELECT COUNT(*)                   AS priced_lines,
       SUM(i.quantity * pp.price) AS list_value
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE) >= pp.valid_from
  AND CAST(o.order_ts AS DATE) <  pp.valid_to;
"""
Q["q40_lines"] = """
SELECT COUNT(*) AS item_lines FROM shop.order_items;
"""
Q["q40_dups"] = """
SELECT i.order_id, i.line_no, COUNT(*) AS matches
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE) >= pp.valid_from
  AND CAST(o.order_ts AS DATE) <  pp.valid_to
GROUP BY i.order_id, i.line_no
HAVING COUNT(*) > 1;
"""
Q["q40_overlap"] = """
SELECT a.product_id,
       a.valid_from AS a_from, a.valid_to AS a_to,
       b.valid_from AS b_from, b.valid_to AS b_to
FROM shop.product_prices a
JOIN shop.product_prices b
  ON  b.product_id = a.product_id
  AND b.valid_from > a.valid_from
  AND b.valid_from < a.valid_to;
"""
# Rapid-fire
Q["q41_right"] = """
SELECT COUNT(*) AS n
FROM shop.payments p
RIGHT JOIN shop.orders o
  ON o.order_id = p.order_id;
"""
Q["q41_left"] = """
SELECT COUNT(*) AS n
FROM shop.orders o
LEFT JOIN shop.payments p
  ON p.order_id = o.order_id;
"""
Q["q42_cross"] = """
SELECT COUNT(*) AS n
FROM shop.customers c, shop.orders o;
"""
Q["q43_wrong"] = """
SELECT COUNT(DISTINCT o.order_id) AS orders_kept
FROM shop.orders o
LEFT JOIN shop.order_items i
  ON i.order_id = o.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND pp.valid_to = DATE '9999-12-31';
"""
Q["q43_fix"] = """
SELECT COUNT(DISTINCT o.order_id) AS orders_kept
FROM shop.orders o
LEFT JOIN shop.order_items i
  ON i.order_id = o.order_id
LEFT JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND pp.valid_to = DATE '9999-12-31';
"""
Q["q44_inner"] = """
SELECT COUNT(*) AS n
FROM shop.order_items i
JOIN (SELECT * FROM shop.product_prices WHERE 1 = 0) pp
  ON pp.product_id = i.product_id;
"""
Q["q44_left"] = """
SELECT COUNT(*) AS n, COUNT(pp.price) AS priced
FROM shop.order_items i
LEFT JOIN (SELECT * FROM shop.product_prices WHERE 1 = 0) pp
  ON pp.product_id = i.product_id;
"""
