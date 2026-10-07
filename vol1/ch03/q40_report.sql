-- Vol. 1, Chapter 3, Question 40 (report)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Inflated by overlapping reference data (Q40).
SELECT COUNT(*)                   AS priced_lines,
       SUM(i.quantity * pp.price) AS list_value
FROM shop.order_items i
JOIN shop.orders o
  ON o.order_id = i.order_id
JOIN shop.product_prices pp
  ON  pp.product_id = i.product_id
  AND CAST(o.order_ts AS DATE) >= pp.valid_from
  AND CAST(o.order_ts AS DATE) <  pp.valid_to;
