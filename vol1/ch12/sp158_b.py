import os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
tmp = tempfile.mkdtemp()
v1, v2 = os.path.join(tmp, "v1"), os.path.join(tmp, "v2")

spark.createDataFrame([(1, "NEW")], "id INT, status STRING") \
     .write.parquet(v1)
spark.createDataFrame([(2, "NEW", "IN")],
                      "id INT, status STRING, country STRING") \
     .write.parquet(v2)

merged = (spark.read.option("mergeSchema", True)
          .parquet(v1, v2))
print(merged.dtypes)
for row in merged.orderBy("id").collect():
    print(tuple(row))
