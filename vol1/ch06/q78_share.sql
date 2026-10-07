-- Vol. 1, Chapter 6, Question 78 (share)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH months AS (
  SELECT DISTINCT month_start FROM shop.calendar
),
paid AS (
  SELECT c.month_start,
         SUM(CASE WHEN p.method = 'CARD'
                  THEN p.amount ELSE 0 END) AS card_amount,
         SUM(p.amount)                      AS all_amount
  FROM shop.payments p
  JOIN shop.calendar c
    ON c.cal_date = CAST(p.paid_ts AS DATE)
  GROUP BY c.month_start
)
SELECT m.month_start,
       ROUND(100.0 * pd.card_amount
             / NULLIF(pd.all_amount, 0), 2) AS card_pct
FROM months m
LEFT JOIN paid pd ON pd.month_start = m.month_start
ORDER BY m.month_start;
