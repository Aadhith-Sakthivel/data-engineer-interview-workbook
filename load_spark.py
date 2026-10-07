"""Load a dataset script into a local Spark session and open a SQL prompt.

Usage:  python load_spark.py [--delta] [script ...]
        (default: every shop script, in order)
--delta creates every table as a Delta Lake table (needs the delta-spark
package: 3.3.x for Spark 3.5, 4.0.x for Spark 4.0). Chapter 7's MERGE,
UPDATE and DELETE statements need it; Spark rejects MERGE on Parquet.
Tested with PySpark 3.5.9 and 4.0.4. Spark 3.5 supports Java 8/11/17;
Spark 4.0 supports Java 17/21.
"""
import glob
import sys
from pyspark.sql import SparkSession

args = sys.argv[1:]
use_delta = "--delta" in args
args = [a for a in args if a != "--delta"]
scripts = args or sorted(
    f for f in glob.glob("datasets/shop/shop_ch*.sql")
    if not f.endswith("_postgres.sql"))

builder = (
    SparkSession.builder.master("local[*]")
    .appName("de-interview-workbook")
    .config("spark.sql.session.timeZone", "UTC")
    # Spark 3.5 creates Hive-format tables by default; this makes plain
    # CREATE TABLE use the default data source instead (Spark 4.0 default).
    .config("spark.sql.legacy.createHiveTableByDefault", "false")
)
if use_delta:
    from delta import configure_spark_with_delta_pip
    builder = (
        builder.config("spark.sql.extensions",
                       "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog",
                "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.sources.default", "delta")
    )
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
else:
    spark = builder.getOrCreate()

for script in scripts:
    with open(script) as f:
        text = "\n".join(
            line for line in f if not line.strip().startswith("--")
        )
    for statement in (s.strip() for s in text.split(";")):
        if statement:
            spark.sql(statement)
    print(f"Loaded {script} on Spark {spark.version}.")
print("Try: spark.sql('SELECT * FROM shop.orders').show()")
