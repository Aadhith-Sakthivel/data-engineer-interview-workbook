-- Vol. 1, Chapter 4, Question 51 (cte)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH customer_spend AS (
  SELECT customer_id, SUM(order_total) AS spend
  FROM shop.orders
  WHERE status <> 'CANCELLED'
  GROUP BY customer_id
)
SELECT customer_id, spend
FROM customer_spend
WHERE spend > (SELECT AVG(spend) FROM customer_spend)
ORDER BY spend DESC;
