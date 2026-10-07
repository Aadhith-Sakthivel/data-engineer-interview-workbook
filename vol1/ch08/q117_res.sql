-- Vol. 1, Chapter 8, Question 117. Evidence query (not printed).
-- Dialect: Portable. Verified on PostgreSQL 16.13, Spark SQL 3.5.9 and 4.0.4.
SELECT (SELECT COUNT(*) FROM shop.order_facts
        WHERE status = 'RETURNED' AND amount > 490) AS a,
       (SELECT COUNT(*) FROM shop.order_facts
        WHERE UPPER(status) = 'RETURNED') AS b;
