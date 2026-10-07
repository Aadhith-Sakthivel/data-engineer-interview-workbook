import os, tempfile
from delta_session import session
spark = session()
path = tempfile.mkdtemp() + "/events"

for i in range(20):                       # 20 tiny appends
    spark.range(i * 5, i * 5 + 5).withColumnRenamed("id", "n") \
         .coalesce(1).write.format("delta").mode("append") \
         .save(path)

def detail():
    d = spark.sql(f"DESCRIBE DETAIL delta.`{path}`").first()
    return d["numFiles"]

def parquet_on_disk():
    return sum(f.endswith(".parquet") for f in os.listdir(path))

def report(when):
    print(f"{when}: files in table {detail()}, "
          f"on disk {parquet_on_disk()}")

report("before")
spark.sql(f"OPTIMIZE delta.`{path}`")
report("after ")
print("rows:", spark.read.format("delta").load(path).count())
