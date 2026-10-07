-- Vol. 1, Chapter 8, Question 118. Evidence query (not printed).
-- Dialect: Spark SQL only (3.5.9 and 4.0.4).
SELECT spark_partition_id() AS part, COUNT(*) AS n
FROM (SELECT /*+ REPARTITION(4, store_id) */ *
      FROM shop.order_facts) r
GROUP BY spark_partition_id()
ORDER BY part;
