-- Vol. 1, Chapter 5, Question 75 (share)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH spend AS (
  SELECT o.customer_id, c.country_code,
         SUM(o.order_total) AS spend
  FROM shop.orders o
  JOIN shop.customers c
    ON c.customer_id = o.customer_id
  WHERE o.status <> 'CANCELLED'
  GROUP BY o.customer_id, c.country_code
)
SELECT customer_id, country_code AS ctry, spend,
       ROUND(100.0 * spend / SUM(spend) OVER (), 2)
         AS pct_total,
       ROUND(100.0 * spend
             / SUM(spend) OVER (PARTITION BY country_code), 2)
         AS pct_country
FROM spend
ORDER BY spend DESC;
