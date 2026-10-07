-- Vol. 1, Chapter 8, Question 113. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS customers
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts
      WHERE status = 'CANCELLED') x
WHERE rn = 1;
