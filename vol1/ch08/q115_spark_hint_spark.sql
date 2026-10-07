-- Vol. 1, Chapter 8, Question 115. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
SET spark.sql.autoBroadcastJoinThreshold = -1;
EXPLAIN FORMATTED
SELECT /*+ BROADCAST(s) */ s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
