"""Spark edge-case checks for Chapter 12 (run on 3.5 and 4.0)."""
import os, tempfile
from pyspark.sql import SparkSession
spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("OFF")
d = tempfile.mkdtemp(); R = []
def check(label, got, want):
    R.append(got == want); print(("ok  " if got == want else "FAIL"), label, got)
e = os.path.join(d, "empty.csv"); open(e, "w").close()
df = spark.read.option("header", True).csv(e)
check("empty csv: rows", df.count(), 0)
check("empty csv: columns", df.columns, [])
h = os.path.join(d, "h.csv"); open(h, "w").write("a,b\n,x\n")
check("empty csv field -> NULL", spark.read.option("header", True).csv(h).first()["a"], None)
p = os.path.join(d, "p")
spark.createDataFrame([(1, "a b"), (2, "x/y")], "id INT, k STRING").write.partitionBy("k").parquet(p)
check("escaped partition dirs", sorted(x for x in os.listdir(p) if "=" in x), ["k=a b", "k=x%2Fy"])
check("escaped values read back", sorted(r["k"] for r in spark.read.parquet(p).collect()), ["a b", "x/y"])
w = os.path.join(d, "w"); spark.createDataFrame([(1,)], "v INT").write.parquet(w)
try:
    spark.read.schema("v STRING").parquet(w).collect()
    check("read int column as string", "no error", "error")
except Exception as ex:
    check("read int column as string", "error", "error")
j = os.path.join(d, "dup.json"); open(j, "w").write('{"a": 1, "a": 2}\n')
try:
    r = spark.read.json(j).collect(); check("json dup key", str(r), "?")
except Exception as ex:
    check("json dup key raises", type(ex).__name__ in ("AnalysisException", "Py4JJavaError") , True)
print(spark.version, "checks:", len(R), "passed:", sum(R))
