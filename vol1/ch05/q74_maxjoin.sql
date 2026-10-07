-- Vol. 1, Chapter 5, Question 74 (maxjoin)
-- Dialect: ANSI SQL. Verified on PostgreSQL 16, Spark SQL 3.5.9 and 4.0.4.
-- Intentionally incorrect: MAX join-back returns 8 rows for 6 customers (Q74).
SELECT COUNT(*) AS rows_out
FROM shop.customer_changes ch
JOIN (SELECT customer_id, MAX(changed_ts) AS max_ts
      FROM shop.customer_changes
      GROUP BY customer_id) m
  ON  m.customer_id = ch.customer_id
  AND m.max_ts      = ch.changed_ts;
