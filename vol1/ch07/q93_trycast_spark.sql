-- Vol. 1, Chapter 7, Question 93 (try_cast)
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
SELECT line_no, try_cast(order_total AS DECIMAL(10,2)) AS total
FROM shop.order_landing ORDER BY line_no;
