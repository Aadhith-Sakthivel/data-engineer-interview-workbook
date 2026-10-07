-- Vol. 1, Chapter 4, Question 54 (scorecard)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
WITH orphan_payments AS (
  SELECT p.payment_id
  FROM shop.payments p
  WHERE NOT EXISTS (SELECT 1 FROM shop.orders o
                    WHERE o.order_id = p.order_id)
),
priced_lines AS (
  SELECT i.order_id, i.line_no, pp.price
  FROM shop.order_items i
  JOIN shop.orders o
    ON o.order_id = i.order_id
  LEFT JOIN shop.product_prices pp
    ON  pp.product_id = i.product_id
    AND CAST(o.order_ts AS DATE) >= pp.valid_from
    AND CAST(o.order_ts AS DATE) <  pp.valid_to
),
unpriced_lines AS (
  SELECT order_id, line_no
  FROM priced_lines
  WHERE price IS NULL
),
multi_priced_lines AS (
  SELECT order_id, line_no
  FROM priced_lines
  GROUP BY order_id, line_no
  HAVING COUNT(*) > 1
)
SELECT 'orphan_payments' AS check_name,
       COUNT(*)          AS failures
FROM orphan_payments
UNION ALL
SELECT 'unpriced_lines', COUNT(*) FROM unpriced_lines
UNION ALL
SELECT 'multi_priced_lines', COUNT(*) FROM multi_priced_lines
ORDER BY check_name;
