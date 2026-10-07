-- Vol. 1, Chapter 8, Question 112. Printed in the chapter.
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT order_id, order_date
FROM shop.order_facts
WHERE customer_id = 42
  AND order_date >= DATE '2026-02-15'
ORDER BY order_date;
