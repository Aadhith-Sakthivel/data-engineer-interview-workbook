-- Vol. 1, Chapter 4, Question 52 (wrongcorr)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: correlates on the inner alias (Q52).
SELECT o.order_id
FROM shop.orders o
WHERE o.order_total > (SELECT AVG(o2.order_total)
                       FROM shop.orders o2
                       WHERE o2.customer_id = o2.customer_id)
ORDER BY o.order_id;
