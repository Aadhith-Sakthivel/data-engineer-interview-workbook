Q = {}

# ---------- Q109 read a plan
Q["q109_pg"] = """PGONLY:
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'RETURNED';
"""
Q["q109_spark"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'RETURNED';
"""
Q["q109_result"] = """
SELECT COUNT(*) AS n FROM shop.order_facts WHERE status = 'RETURNED'
"""

# ---------- Q110 seq vs index
Q["q110_rare"] = """PGONLY:
EXPLAIN
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'RETURNED';
"""
Q["q110_common"] = """PGONLY:
EXPLAIN
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'DELIVERED';
"""
Q["q110_sizes"] = """PGONLY:
SELECT relname, relpages, reltuples
FROM pg_class
WHERE relname IN ('order_facts', 'ix_of_status')
ORDER BY relname;
"""
Q["q110_forced"] = """PGONLY:
SET enable_seqscan = off;
EXPLAIN
SELECT order_id, amount
FROM shop.order_facts
WHERE status = 'DELIVERED';
"""

# ---------- Q111 sargable
Q["q111_bad"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE EXTRACT(YEAR  FROM order_date) = 2026
  AND EXTRACT(MONTH FROM order_date) = 3
  AND EXTRACT(DAY   FROM order_date) = 15;
"""
Q["q111_good"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-15'
  AND order_date <  DATE '2026-03-16';
"""
Q["q111_bad_res"] = """
SELECT COUNT(*) AS n
FROM shop.order_facts
WHERE EXTRACT(YEAR  FROM order_date) = 2026
  AND EXTRACT(MONTH FROM order_date) = 3
  AND EXTRACT(DAY   FROM order_date) = 15
"""
Q["q111_good_res"] = """
SELECT COUNT(*) AS n
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-15'
  AND order_date <  DATE '2026-03-16'
"""
Q["q111_spark_fn"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT COUNT(*)
FROM shop.order_facts
WHERE MONTH(order_date) = 3;
"""
Q["q111_spark_range"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date >= DATE '2026-03-01'
  AND order_date <  DATE '2026-04-01';
"""

# ---------- Q112 composite index
Q["q112_both"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT order_id, order_date
FROM shop.order_facts
WHERE customer_id = 42
  AND order_date >= DATE '2026-02-15'
ORDER BY order_date;
"""
Q["q112_second"] = """PGONLY:
BEGIN;
DROP INDEX shop.ix_of_date;
EXPLAIN (COSTS OFF)
SELECT COUNT(*)
FROM shop.order_facts
WHERE order_date = DATE '2026-03-15';
ROLLBACK;
"""
Q["q112_both_res"] = """
SELECT order_id, order_date
FROM shop.order_facts
WHERE customer_id = 42
  AND order_date >= DATE '2026-02-15'
ORDER BY order_date
"""

# ---------- Q113 pushdown and equivalence
Q["q113_pushed"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT *
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts) x
WHERE customer_id = 42 AND rn = 1;
"""
Q["q113_blocked"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT *
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts) x
WHERE status = 'CANCELLED' AND rn = 1;
"""
Q["q113_spark_pushed"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT *
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts) x
WHERE customer_id = 42 AND rn = 1;
"""
Q["q113_spark_blocked"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT *
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts) x
WHERE status = 'CANCELLED' AND rn = 1;
"""
Q["q113_outside"] = """
SELECT COUNT(*) AS customers
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts) x
WHERE status = 'CANCELLED' AND rn = 1;
"""
Q["q113_inside"] = """
SELECT COUNT(*) AS customers
FROM (SELECT order_id, customer_id, status,
             ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY order_date DESC, order_id DESC) AS rn
      FROM shop.order_facts
      WHERE status = 'CANCELLED') x
WHERE rn = 1;
"""

# ---------- Q114 pre-aggregation
Q["q114_fact"] = """
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status <> 'CANCELLED'
  AND f.order_date >= DATE '2026-03-01'
  AND f.order_date <  DATE '2026-04-01'
GROUP BY s.region
ORDER BY s.region;
"""
Q["q114_summary"] = """
SELECT s.region, SUM(d.revenue) AS revenue
FROM shop.daily_store_sales d
JOIN shop.stores s ON s.store_id = d.store_id
WHERE d.order_date >= DATE '2026-03-01'
  AND d.order_date <  DATE '2026-04-01'
GROUP BY s.region
ORDER BY s.region;
"""
Q["q114_customers"] = """
SELECT (SELECT SUM(customers)
        FROM shop.daily_store_sales
        WHERE order_date >= DATE '2026-03-01'
          AND order_date <  DATE '2026-04-01') AS summed,
       (SELECT COUNT(DISTINCT customer_id)
        FROM shop.order_facts
        WHERE status <> 'CANCELLED'
          AND order_date >= DATE '2026-03-01'
          AND order_date <  DATE '2026-04-01') AS actual;
"""
Q["q114_rows"] = """
SELECT (SELECT COUNT(*) FROM shop.order_facts) AS fact_rows,
       (SELECT COUNT(*) FROM shop.daily_store_sales) AS summary_rows
"""

# ---------- Q115 join strategies
Q["q115_pg_hash"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
"""
Q["q115_pg_nl"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT f.order_id, s.region
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.customer_id = 42;
"""
Q["q115_spark_default"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
"""
Q["q115_spark_smj"] = """SPARKONLY:
SET spark.sql.autoBroadcastJoinThreshold = -1;
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
"""
Q["q115_spark_hint"] = """SPARKONLY:
SET spark.sql.autoBroadcastJoinThreshold = -1;
EXPLAIN FORMATTED
SELECT /*+ BROADCAST(s) */ s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region;
"""
Q["q115_threshold"] = "SPARKONLY:SET spark.sql.autoBroadcastJoinThreshold"
Q["q115_result"] = """
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts f
JOIN shop.stores s ON s.store_id = f.store_id
GROUP BY s.region
ORDER BY s.region
"""

# ---------- Q116 partition pruning
Q["q116_pg_key"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01';
"""
Q["q116_pg_date"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
"""
Q["q116_pg_both"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
"""
Q["q116_pg_fn"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE EXTRACT(MONTH FROM order_month) = 3;
"""
Q["q116_sp_key"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
"""
Q["q116_sp_date"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20';
"""
Q["q116_sp_fn"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT SUM(amount)
FROM shop.order_facts_p
WHERE MONTH(order_month) = 3;
"""
Q["q116_res_both"] = """
SELECT SUM(amount) AS s
FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20'
"""
Q["q116_res_date"] = """
SELECT SUM(amount) AS s
FROM shop.order_facts_p
WHERE order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20'
"""

# ---------- Q117 pushdown vs skipping
Q["q117_pushed"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT order_id
FROM shop.order_facts
WHERE status = 'RETURNED' AND amount > 490;
"""
Q["q117_not_pushed"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT order_id
FROM shop.order_facts
WHERE UPPER(status) = 'RETURNED';
"""
Q["q117_res"] = """
SELECT (SELECT COUNT(*) FROM shop.order_facts
        WHERE status = 'RETURNED' AND amount > 490) AS a,
       (SELECT COUNT(*) FROM shop.order_facts
        WHERE UPPER(status) = 'RETURNED') AS b
"""
Q["q117_files"] = """SPARKONLY:
SELECT COUNT(DISTINCT _metadata.file_path) AS files,
       COUNT(*) AS n FROM shop.order_facts
"""
Q["q117_datespread"] = """SPARKONLY:
SELECT _metadata.file_path AS f, MIN(order_date) AS mn, MAX(order_date) AS mx, COUNT(*) AS n
FROM shop.order_facts GROUP BY _metadata.file_path
"""

# ---------- Q118 data movement
Q["q118_agg"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT store_id, COUNT(*) AS orders
FROM shop.order_facts
GROUP BY store_id;
"""
Q["q118_skew"] = """SPARKONLY:
SELECT spark_partition_id() AS part, COUNT(*) AS n
FROM (SELECT /*+ REPARTITION(4, store_id) */ *
      FROM shop.order_facts) r
GROUP BY spark_partition_id()
ORDER BY part;
"""
Q["q118_distinct"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT store_id, COUNT(DISTINCT customer_id) AS customers
FROM shop.order_facts
GROUP BY store_id;
"""
Q["q118_confs"] = """SPARKONLY:SET spark.sql.adaptive.skewJoin.enabled"""
Q["q118_confs2"] = """SPARKONLY:SET spark.sql.adaptive.enabled"""
Q["q118_pg_agg"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT store_id, COUNT(*) AS orders
FROM shop.order_facts
GROUP BY store_id;
"""

# ---------- Q119 diagnose: stale statistics
Q["q119_setup"] = """PGONLY:
CREATE TABLE shop.order_facts_s
  WITH (autovacuum_enabled = false) AS
SELECT * FROM shop.order_facts
WHERE order_date < DATE '2026-04-01';
ANALYZE shop.order_facts_s;
INSERT INTO shop.order_facts_s
SELECT * FROM shop.order_facts
WHERE order_date >= DATE '2026-04-01';
"""
Q["q119_stale"] = """PGONLY:
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT COUNT(*)
FROM shop.order_facts_s
WHERE order_date >= DATE '2026-04-01';
"""
Q["q119_analyze"] = """PGONLY:
ANALYZE shop.order_facts_s;
"""
Q["q119_fresh"] = """PGONLY:
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT COUNT(*)
FROM shop.order_facts_s
WHERE order_date >= DATE '2026-04-01';
"""
Q["q119_cbo"] = "SPARKONLY:SET spark.sql.cbo.enabled"

# ---------- Q120 capstone
Q["q120_slow_pg"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region;
"""
Q["q120_fast_pg"] = """PGONLY:
EXPLAIN (COSTS OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND f.order_month = DATE '2026-04-01'
GROUP BY s.region;
"""
Q["q120_slow_sp"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region;
"""
Q["q120_fast_sp"] = """SPARKONLY:
EXPLAIN FORMATTED
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND f.order_month = DATE '2026-04-01'
GROUP BY s.region;
"""
Q["q120_slow_res"] = """
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region
ORDER BY s.region
"""
Q["q120_fast_res"] = """
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND f.order_month = DATE '2026-04-01'
GROUP BY s.region
ORDER BY s.region
"""
Q["q120_pg_analyze"] = """PGONLY:
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND f.order_month = DATE '2026-04-01'
GROUP BY s.region;
"""
Q["pg_settings"] = """PGONLY:
SELECT name, setting FROM pg_settings
WHERE name IN ('random_page_cost','seq_page_cost','work_mem',
 'default_statistics_target','effective_cache_size','jit',
 'max_parallel_workers_per_gather','enable_partition_pruning')
ORDER BY name
"""

Q["q116_m_both"] = """SPARKMETRICS:
SELECT SUM(amount) FROM shop.order_facts_p
WHERE order_month = DATE '2026-03-01'
  AND order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20'
"""
Q["q116_m_date"] = """SPARKMETRICS:
SELECT SUM(amount) FROM shop.order_facts_p
WHERE order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20'
"""
Q["q116_m_fn"] = """SPARKMETRICS:
SELECT SUM(amount) FROM shop.order_facts_p
WHERE MONTH(order_month) = 3
"""
Q["q117_m_unsorted"] = """SPARKMETRICS:
SELECT SUM(amount) FROM shop.order_facts
WHERE order_date >= DATE '2026-03-10'
  AND order_date <  DATE '2026-03-20'
"""
Q["q117_m_upper"] = """SPARKMETRICS:
SELECT COUNT(*) FROM shop.order_facts
WHERE UPPER(status) = 'RETURNED'
"""
Q["q117_m_eq"] = """SPARKMETRICS:
SELECT COUNT(*) FROM shop.order_facts
WHERE status = 'RETURNED'
"""
Q["q110_spark_index"] = """SPARKONLY:
CREATE INDEX ix_sp_status ON shop.order_facts (status)
"""
Q["q119_spark_analyze"] = """SPARKONLY:
ANALYZE TABLE shop.order_facts COMPUTE STATISTICS;
DESCRIBE EXTENDED shop.order_facts
"""
Q["q120_slow_est"] = """PGONLY:
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT s.region, SUM(f.amount) AS revenue
FROM shop.order_facts_p f
JOIN shop.stores s ON s.store_id = f.store_id
WHERE f.status = 'DELIVERED'
  AND EXTRACT(YEAR  FROM f.order_date) = 2026
  AND EXTRACT(MONTH FROM f.order_date) = 4
GROUP BY s.region;
"""
