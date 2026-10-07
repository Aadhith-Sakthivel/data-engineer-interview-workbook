-- Vol. 1, Chapter 4, Question 49 (exists)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.customer_id, c.country_code
FROM shop.customers c
WHERE EXISTS (
        SELECT 1
        FROM shop.orders o
        WHERE o.customer_id  = c.customer_id
          AND o.status       = 'DELIVERED'
          AND o.ship_country <> c.country_code)
ORDER BY c.customer_id;
