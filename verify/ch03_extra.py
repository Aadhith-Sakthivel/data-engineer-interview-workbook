X = {}
X["x34_neq"] = """SELECT o1.order_id AS a, o2.order_id AS b FROM shop.orders o1 JOIN shop.orders o2 ON o2.customer_id = o1.customer_id AND o2.order_id <> o1.order_id AND o2.order_ts < o1.order_ts + INTERVAL '21' DAY AND o2.order_ts > o1.order_ts - INTERVAL '21' DAY ORDER BY a, b"""
X["x37_all"] = """WITH o AS (SELECT CAST(order_ts AS DATE) AS d, COUNT(*) AS orders FROM shop.orders GROUP BY CAST(order_ts AS DATE)), p AS (SELECT CAST(paid_ts AS DATE) AS d, SUM(amount) AS paid FROM shop.payments GROUP BY CAST(paid_ts AS DATE)) SELECT COUNT(*) AS days, SUM(p.paid) AS paid FROM o FULL OUTER JOIN p ON p.d = o.d"""
X["x31_leftfilter_on"] = """SELECT COUNT(DISTINCT c.customer_id) AS customers_out FROM shop.customers c LEFT JOIN shop.orders o ON o.customer_id = c.customer_id AND c.loyalty_tier = 'GOLD'"""
X["x40_samestart"] = """SELECT product_id, valid_from, COUNT(*) AS n FROM shop.product_prices GROUP BY product_id, valid_from HAVING COUNT(*) > 1"""
