-- Vol. 1, Chapter 3, Question 34 (fix)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT o1.customer_id, o1.order_id AS first_order,
       o2.order_id AS repeat_order
FROM shop.orders o1
JOIN shop.orders o2
  ON  o2.customer_id = o1.customer_id
  AND o2.order_ts >  o1.order_ts
  AND o2.order_ts <  o1.order_ts + INTERVAL '21' DAY
ORDER BY o1.customer_id, first_order;
