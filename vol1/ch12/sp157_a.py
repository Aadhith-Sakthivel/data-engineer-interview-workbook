import os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
tmp = tempfile.mkdtemp()

csv_path = os.path.join(tmp, "stores.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("zip,amount,day\n"
            "007,10,2026-03-01\n560,x,2026-03-02\n")
inferred = (spark.read.option("header", True)
            .option("inferSchema", True).csv(csv_path))
print(inferred.dtypes)
print([tuple(r) for r in inferred.select("zip").collect()])

json_path = os.path.join(tmp, "events.jsonl")
with open(json_path, "w", encoding="utf-8") as f:
    f.write('{"id": 1, "v": 5}\n{"id": 2, "v": "five"}\n')
print(spark.read.json(json_path).dtypes)
