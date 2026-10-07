import datetime, decimal, os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
path = os.path.join(tempfile.mkdtemp(), "orders_parquet")

df = spark.createDataFrame(
    [(5001, "007", decimal.Decimal("2400.00"),
      datetime.date(2026, 3, 1), None)],
    "order_id INT, zip STRING, total DECIMAL(10,2), "
    "order_date DATE, promo STRING")
df.write.parquet(path)

back = spark.read.parquet(path)           # schema from the file
for name, dtype in back.dtypes:
    print(name, dtype)
for value in back.collect()[0]:
    print(repr(value))
