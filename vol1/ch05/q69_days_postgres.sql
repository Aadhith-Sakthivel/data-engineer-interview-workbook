-- Vol. 1, Chapter 5, Question 69 (day difference, postgres syntax)
-- Engine-specific: verified on PostgreSQL 16.
SELECT order_id, CAST(order_ts AS DATE) - CAST(LAG(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts, order_id) AS DATE) AS days FROM shop.orders WHERE customer_id = 102 ORDER BY order_id;
