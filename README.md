# Data Engineer Interview Workbook Series — Companion Repository

Runnable datasets and solutions for both volumes:

- **Vol. 1** — *The Data Engineer Interview Workbook* (SQL, Python, DE Fundamentals, Kafka)
- **Vol. 2** — *The Advanced Data Engineer Interview Workbook* (PySpark, System Design, Behavioral)

Repository: https://github.com/Aadhith-Sakthivel/data-engineer-interview-workbook

This repository currently contains the companion files for Vol. 1. Vol. 2 files will be added when that book is written.

## Layout

```
datasets/                     Shared synthetic datasets (used by both volumes)
  shop/shop_ch01.sql          Tables used from Vol. 1, Chapter 1 (PostgreSQL + Spark SQL)
  shop/shop_ch02.sql          Adds daily_order_stats (load after shop_ch01.sql)
  shop/shop_ch03.sql          Adds payments, order_items, order_items_tgt, product_prices
  shop/shop_ch04.sql          Adds load_audit
  shop/shop_ch05.sql          Adds customer_changes (CDC-style change feed)
  shop/shop_ch06.sql          Adds calendar (date spine) and customer_events
  shop/shop_ch07.sql          Adds order_landing, order_feed, order_feed_hist, dw_orders,
                              dim_customer, customer_snapshot (ETL; reload to reset)
  shop/shop_ch08.sql          Adds digits, stores, order_facts (30,000 generated rows),
                              daily_store_sales
  shop/shop_ch08_postgres.sql PostgreSQL only: indexes, partitioned order_facts_p, ANALYZE
  shop/shop_ch08_spark.sql    Spark only: order_facts_p partitioned Parquet table
vol1/chNN/                    Code for Vol. 1, Chapter NN (SQL queries, Python files, Kafka
                              scripts), one file per printed example
STYLE.md                      Series style sheet
load_postgres.sh              Load a dataset into PostgreSQL
load_spark.py                 Load a dataset into a local Spark session
verify/                       Re-run harnesses and recorded outputs (see "Re-running the checks")
```

Chapter 7 changes tables. Reload `shop_ch07.sql` before each question unless the file header says it continues from an earlier question. On Spark, run `python load_spark.py --delta` from a directory without an existing non-Delta `spark-warehouse/`, so the tables support `MERGE`, `UPDATE` and `DELETE`.

Files named `*_wrong.sql` are the intentionally incorrect versions discussed in the book. Files ending `_spark.sql` or `_postgres.sql` use engine-specific syntax.

## Tested versions

These are the versions the book's examples were run on, as recorded in each chapter's QC report. They are the tested versions, not minimum requirements, and not every combination of them was tested: each row lists the chapters it applies to.

| Software | Tested version(s) | Chapters |
|---|---|---|
| PostgreSQL | 16.13 | 1–8, 18, 20, 22, 23 |
| Apache Spark (PySpark) | 3.5.9 (ANSI mode off, the default) and 4.0.4 (ANSI mode on, the default) | 1–8, 12, 18–20, 22 |
| Java for Spark | Spark 3.5.9 on Java 17 (Chapter 1 also on Java 21); Spark 4.0.4 on Java 21 | 1–6 (see note) |
| Delta Lake (delta-spark) | 3.3.3 with Spark 3.5.9; 4.0.1 with Spark 4.0.4 | 7, 19, 20 |
| DuckDB | 1.5.6 (one dialect note only) | 1 |
| Python (CPython) | 3.11.15, 3.12.3 and 3.13.13 | 9–17, 19–23, 25, 26 |
| pyarrow | 25.0.1 | 19 |
| PyIceberg | 0.12.0 (SQLite `SqlCatalog`, local file system) | 19 |
| Apache Airflow | 3.1.8 | 21 |
| cryptography | 46.0.7 on Python 3.11; 41.0.7 on Python 3.12 and 3.13 | 23 |
| Apache Kafka | 4.3.1 (3-node KRaft cluster, combined mode, on localhost); OpenJDK 21.0.10 recorded in Chapter 24 | 24–27 |
| confluent-kafka / librdkafka | 2.15.1 / 2.15.1 | 25, 26 |
| fastavro and Apache Avro (Python) | 1.12.2 and 1.12.2 | 26 |

Notes:
- Java: the QC reports for Chapters 1–6 record Java 17 for Spark 3.5.9 and Java 21 for Spark 4.0.4; Chapter 1 also ran Spark 3.5.9 on Java 21 with identical results. Later reports don't record the Java version. Spark 3.5 documents support for Java 8/11/17 and Spark 4.0 for Java 17/21.
- Chapter 26 (Q311) describes schema-registry compatibility from registry source code and the Apache Avro checker; no live schema registry was run.
- Chapter 27 uses only the FileStream connectors shipped with Kafka 4.3.1, plus `curl` and `jq`.

## Quick start

PostgreSQL:
```bash
createdb workbook
./load_postgres.sh workbook
psql -d workbook -f vol1/ch01/q02_fix.sql
```

Spark:
```bash
pip install "pyspark==4.0.*"      # or 3.5.*
python -i load_spark.py
>>> spark.sql(open("vol1/ch01/q02_fix.sql").read().rstrip().rstrip(";")).show()
```

On Databricks, run the dataset script in a SQL notebook; `CREATE TABLE` creates Delta tables there.

## Kafka chapters (24–27): setup

The Kafka scripts need a local Apache Kafka 4.3.1 download (Scala 2.13 build) and a Java runtime. Nothing in them refers to a fixed install location:

```bash
export KAFKA_HOME=/path/to/kafka_2.13-4.3.1        # required: contains bin/kafka-topics.sh
export KAFKA_DATA_DIR=$HOME/dewb-kafka-data        # optional; default: ${TMPDIR:-/tmp}/dewb-kafka-data
```

- `vol1/chNN/cluster.sh format|start|stop|stopnode N|startnode N` manages a 3-node KRaft cluster on localhost (brokers on ports 19092, 29092 and 39092; controllers on 19093, 29093 and 39093). **`format` deletes `KAFKA_DATA_DIR`**, so point it at a directory used only for this.
- The commands in the book assume `B=localhost:19092`, and Kafka's `bin` directory on `PATH`: `export PATH="$KAFKA_HOME/bin:$PATH"`.
- Chapter 27's worker configuration, `vol1/ch27/connect.properties`, sets `plugin.path=${KAFKA_HOME}/libs/connect-file-4.3.1.jar`. `run_ch27.py` substitutes your `KAFKA_HOME` when it copies the file. If you start the worker yourself, replace `${KAFKA_HOME}` with your path first. The book prints the path used on the test machine. Chapter 27 also uses `/tmp/c27` as its scratch directory, as printed in the book.
- Chapters 25 and 26 need `pip install confluent-kafka==2.15.1`; Chapter 26 also needs `fastavro==1.12.2` and `avro==1.12.2`.

## Re-running the checks

SQL chapters (PostgreSQL connection taken from `PGHOST`, `PGPORT` and `PGUSER`; Spark runs need PySpark, plus delta-spark for Chapters 7, 19 and 20):

```bash
cd verify
python run_ch01.py pg          # or spark35 / spark40; also run_ch02 … run_ch08, run_ch18, run_ch20, run_ch22, run_ch23
python regress.py pg           # Chapters 1–6 against the full dataset; compares with the recorded chNN_pg.json
```

Each `run_chNN.py` rewrites `verify/chNN_<engine>.json`. `git diff` then shows any difference from the recorded results.

Python chapters (9–17): `python verify/chNN/tests_chNN.py` runs that chapter's edge-case tests against the files in `vol1/chNN/`.

Kafka chapters (with `KAFKA_HOME` set, from each chapter directory):

```bash
cd vol1/ch24 && python run_ch24.py /tmp/ch24.json   # compare with run1.json
cd vol1/ch25 && python run_ch25.py                  # rewrites ch25_runs.json (needs python3.11/3.12/3.13)
cd vol1/ch26 && python run_ch26.py                  # rewrites ch26_runs.json
cd vol1/ch27 && python run_ch27.py /tmp/ch27.json   # compare with ch27_runs.json["run1"]
```

## Data

All data is synthetic. Names are invented, and email addresses in the datasets use the reserved `example.com` domain. Credentials that appear in examples are deliberately fake, for instance `db_password = hunter2-not-real` and the AWS documentation example key `AKIAIOSFODNN7EXAMPLE` in Chapter 23 (see `vol1/ch23/SOURCES.md`).

## License

The code and datasets in this repository are released under the MIT License (see `LICENSE`). Short quotations from third-party documentation in the `SOURCES.md` files remain the property of their owners and are included for attribution. The book itself is not covered by this license.
