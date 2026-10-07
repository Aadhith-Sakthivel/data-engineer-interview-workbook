-- Vol. 1, Chapter 4, Question 53 (pipeline)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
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
