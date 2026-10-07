-- Vol. 1, Chapter 5, Question 61 (dialect note)
-- QUALIFY is not standard SQL. Rejected with a syntax error by
-- PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4 (verified).
SELECT order_id FROM shop.orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id
                           ORDER BY order_total DESC, order_id) = 1;
