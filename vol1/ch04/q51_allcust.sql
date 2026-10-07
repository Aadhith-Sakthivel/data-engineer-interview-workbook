-- Vol. 1, Chapter 4, Question 51 (allcust)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH customer_spend AS (
  SELECT c.customer_id,
         COALESCE(SUM(o.order_total), 0) AS spend
  FROM shop.customers c
  LEFT JOIN shop.orders o
    ON  o.customer_id = c.customer_id
    AND o.status <> 'CANCELLED'
  GROUP BY c.customer_id
)
SELECT ROUND(AVG(spend), 2) AS avg_all_customers
FROM customer_spend;
