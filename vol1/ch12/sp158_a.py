import os, tempfile
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
path = os.path.join(tempfile.mkdtemp(), "events.jsonl")
with open(path, "w", encoding="utf-8") as f:
    f.write('{"id": 1, "v": 5}\n{"id": 2, "v": "five"}\n'
            '{"id": 3\n')

schema = "id INT, v INT, _corrupt_record STRING"
df = (spark.read.schema(schema)
      .option("mode", "PERMISSIVE")
      .option("columnNameOfCorruptRecord", "_corrupt_record")
      .json(path))
for row in df.collect():
    print(tuple(row))

try:
    (spark.read.schema("id INT, v INT")
     .option("mode", "FAILFAST").json(path).collect())
except Exception as exc:
    print("FAILFAST raised", type(exc).__name__)
