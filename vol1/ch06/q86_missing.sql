-- Vol. 1, Chapter 6, Question 86 (missing)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH expected AS (
  SELECT k.country_code, c.cal_date
  FROM (SELECT DISTINCT country_code
        FROM shop.customers) k
  CROSS JOIN shop.calendar c
  WHERE c.cal_date BETWEEN DATE '2026-04-01'
                       AND DATE '2026-04-05'
)
SELECT e.country_code,
       COUNT(*)        AS missing_days,
       MIN(e.cal_date) AS first_missing
FROM expected e
LEFT JOIN shop.daily_order_stats s
  ON  s.ship_country = e.country_code
  AND s.stat_date    = e.cal_date
WHERE s.stat_date IS NULL
GROUP BY e.country_code
ORDER BY e.country_code;
