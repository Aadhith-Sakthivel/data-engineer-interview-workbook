import datetime, decimal, os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
tmp = tempfile.mkdtemp()
df = spark.createDataFrame(
    [(1, "007", decimal.Decimal("10.50"),
      datetime.date(2026, 3, 1)),
     (2, None, None, None)],
    "id INT, zip STRING, total DECIMAL(10,2), day DATE")

df.write.option("header", True).csv(tmp + "/csv")
df.write.json(tmp + "/json")
df.write.parquet(tmp + "/parquet")

back = {
    "csv": spark.read.option("header", True)
                .option("inferSchema", True).csv(tmp + "/csv"),
    "json": spark.read.json(tmp + "/json"),
    "parquet": spark.read.parquet(tmp + "/parquet"),
}
for fmt, d in back.items():
    first = d.orderBy("id").first()
    print(fmt, dict(d.dtypes)["zip"], dict(d.dtypes)["total"],
          repr(first["zip"]))
