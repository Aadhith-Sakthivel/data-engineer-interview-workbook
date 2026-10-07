-- Vol. 1, Chapter 6, Question 77 (pivot)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
SELECT c.month_start,
       COUNT(*) AS orders,
       SUM(CASE WHEN o.status = 'PLACED'    THEN 1 ELSE 0 END)
         AS placed,
       SUM(CASE WHEN o.status = 'SHIPPED'   THEN 1 ELSE 0 END)
         AS shipped,
       SUM(CASE WHEN o.status = 'DELIVERED' THEN 1 ELSE 0 END)
         AS deliv,
       SUM(CASE WHEN o.status = 'CANCELLED' THEN 1 ELSE 0 END)
         AS cancel,
       SUM(CASE WHEN o.status NOT IN ('PLACED', 'SHIPPED',
                                      'DELIVERED', 'CANCELLED')
                  OR o.status IS NULL
                THEN 1 ELSE 0 END) AS other
FROM shop.orders o
JOIN shop.calendar c
  ON c.cal_date = CAST(o.order_ts AS DATE)
GROUP BY c.month_start
ORDER BY c.month_start;
