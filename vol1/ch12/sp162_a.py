import glob, os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
tmp = tempfile.mkdtemp()
df = spark.range(10_000).selectExpr("id", "id % 7 AS k")

def files(path):
    return len(glob.glob(os.path.join(path, "*.parquet")))

df.repartition(50).write.parquet(tmp + "/many")
df.repartition(50).coalesce(2).write.parquet(tmp + "/few")
(df.repartition(1).write.option("maxRecordsPerFile", 3000)
   .parquet(tmp + "/capped"))
print(files(tmp + "/many"), files(tmp + "/few"),
      files(tmp + "/capped"))
print(spark.read.parquet(tmp + "/many").count())
