import os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
path = os.path.join(tempfile.mkdtemp(), "by_zip")

rows = [(1, "007"), (2, "560"), (3, None)]
(spark.createDataFrame(rows, "id INT, zip STRING")
      .write.partitionBy("zip").parquet(path))
print(sorted(d for d in os.listdir(path) if "=" in d))

inferred = spark.read.parquet(path)
print(inferred.dtypes)
print(sorted(tuple(r) for r in inferred.collect()
             if r["zip"] is not None))

spark.conf.set(
    "spark.sql.sources.partitionColumnTypeInference.enabled",
    "false")
as_text = spark.read.parquet(path)
print(as_text.dtypes)
print(sorted(tuple(r) for r in as_text.collect()
             if r["zip"] is not None))
