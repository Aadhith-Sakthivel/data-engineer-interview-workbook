-- Vol. 1, Chapter 5, Question 62 (flag)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT *
FROM (
  SELECT payment_id, order_id, amount,
         COUNT(*) OVER (PARTITION BY order_id)
           AS payments_for_order
  FROM shop.payments
) p
WHERE payments_for_order > 1
ORDER BY payment_id;
