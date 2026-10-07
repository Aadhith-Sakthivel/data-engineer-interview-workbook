-- Vol. 1, Chapter 5, Question 60 (multi)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT *
FROM (
  SELECT order_id, ship_country AS ctry,
         SUM(order_total) OVER (PARTITION BY customer_id)
           AS cust_total,
         SUM(order_total) OVER (PARTITION BY ship_country)
           AS ctry_total,
         SUM(order_total) OVER () AS grand_total
  FROM shop.orders
) w
WHERE order_id IN (5001, 5007, 5012)
ORDER BY order_id;
