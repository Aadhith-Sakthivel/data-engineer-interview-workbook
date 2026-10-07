-- Vol. 1, Chapter 8, Question 117. Evidence query (not printed).
-- Dialect: Spark SQL; run with spark.sql.adaptive.enabled=false and read the scan node's SQL metrics (see verify/run_ch08.py).
SELECT COUNT(*) FROM shop.order_facts
WHERE UPPER(status) = 'RETURNED';
