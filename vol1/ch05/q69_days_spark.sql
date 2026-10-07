-- Vol. 1, Chapter 5, Question 69 (day difference, spark syntax)
-- Engine-specific: verified on Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, DATEDIFF(CAST(order_ts AS DATE), CAST(LAG(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts, order_id) AS DATE)) AS days FROM shop.orders WHERE customer_id = 102 ORDER BY order_id;
