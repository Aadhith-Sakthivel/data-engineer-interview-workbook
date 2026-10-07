-- Vol. 1, Chapter 8, Question 116. Evidence query (not printed).
-- Dialect: Spark SQL; run with spark.sql.adaptive.enabled=false and read the scan node's SQL metrics (see verify/run_ch08.py).
SELECT SUM(amount) FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
