import gzip, os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
spark.conf.set("spark.sql.files.maxPartitionBytes", "256k")
tmp = tempfile.mkdtemp()
text = "id,v\n" + "".join(f"{i},{i % 7}\n"
                          for i in range(200_000))
plain = os.path.join(tmp, "big.csv")
packed = os.path.join(tmp, "big.csv.gz")
with open(plain, "w") as f:
    f.write(text)
with gzip.open(packed, "wt") as f:
    f.write(text)

for p in (plain, packed):
    df = spark.read.option("header", True).csv(p)
    print(os.path.basename(p), df.count(),
          df.rdd.getNumPartitions())
print(spark.conf.get("spark.sql.parquet.compression.codec"))
