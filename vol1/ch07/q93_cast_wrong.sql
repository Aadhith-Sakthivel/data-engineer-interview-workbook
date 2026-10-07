-- Vol. 1, Chapter 7, Question 93 (bare CAST, intentionally fragile)
-- Dialect: Behavior differs: PostgreSQL errors, Spark 3.5 returns NULL, Spark 4.0 errors.
SELECT line_no, CAST(order_total AS DECIMAL(10,2)) AS total
FROM shop.order_landing;
