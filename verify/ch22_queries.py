# Chapter 22 SQL steps (read-only checks on the shop tables).
S = {}
T = {}
S["q265_rules"] = """
SELECT 'orders.status in domain' AS rule,
       COUNT(*) AS checked,
       SUM(CASE WHEN status IS NULL
                  OR status NOT IN ('PLACED', 'SHIPPED',
                                    'DELIVERED', 'CANCELLED')
                THEN 1 ELSE 0 END) AS failed
FROM shop.orders
UNION ALL
SELECT 'orders.order_total >= 0', COUNT(order_total),
       SUM(CASE WHEN order_total < 0 THEN 1 ELSE 0 END)
FROM shop.orders
UNION ALL
SELECT 'customers.email not null', COUNT(*),
       SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END)
FROM shop.customers
UNION ALL
SELECT 'payments.order_id not null', COUNT(*),
       SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END)
FROM shop.payments
UNION ALL
SELECT 'payments.order_id exists', COUNT(order_id),
       SUM(CASE WHEN order_id IS NOT NULL
                 AND order_id NOT IN (SELECT order_id
                                      FROM shop.orders)
                THEN 1 ELSE 0 END)
FROM shop.payments;
"""
T["q265"] = ["q265_rules"]

S["q266_grain"] = """
SELECT 'order_items by order_id' AS key_tested,
       COUNT(*) - COUNT(DISTINCT order_id) AS extra_rows
FROM shop.order_items
UNION ALL
SELECT 'order_items by (order_id, line_no)',
       COUNT(*) - (SELECT COUNT(*) FROM (
         SELECT DISTINCT order_id, line_no
         FROM shop.order_items) k)
FROM shop.order_items
UNION ALL
SELECT 'product_prices by (product, valid_from)',
       COUNT(*) - (SELECT COUNT(*) FROM (
         SELECT DISTINCT product_id, valid_from
         FROM shop.product_prices) k)
FROM shop.product_prices;
"""
S["q266_overlap"] = """
SELECT a.product_id, a.valid_from, a.valid_to,
       b.valid_from AS overlaps_from
FROM shop.product_prices a
JOIN shop.product_prices b
  ON a.product_id = b.product_id
 AND a.valid_from < b.valid_from
 AND b.valid_from < a.valid_to
ORDER BY a.product_id;
"""
T["q266"] = ["q266_grain", "q266_overlap"]

S["q269_drop"] = """
SELECT stat_date, ship_country, orders_placed AS placed,
       prev_day,
       CASE WHEN orders_placed < 0.5 * prev_day
            THEN 'FLAG' ELSE 'ok' END AS result
FROM (SELECT stat_date, ship_country, orders_placed,
             LAG(orders_placed) OVER (
               PARTITION BY ship_country
               ORDER BY stat_date) AS prev_day
      FROM shop.daily_order_stats) d
WHERE prev_day IS NOT NULL
ORDER BY ship_country, stat_date;
"""
T["q269"] = ["q269_drop"]
