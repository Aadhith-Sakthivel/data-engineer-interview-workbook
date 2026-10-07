-- Vol. 1, Chapter 4, Question 49 (rowin)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT COUNT(*) AS n
FROM shop.orders
WHERE (customer_id, ship_country) IN
      (SELECT customer_id, country_code
       FROM shop.customers);
