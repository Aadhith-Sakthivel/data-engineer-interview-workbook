import os, tempfile
from delta_session import session
spark = session()
path = tempfile.mkdtemp() + "/orders"
t = f"delta.`{path}`"

spark.sql(f"CREATE TABLE {t} (order_id INT, status STRING) "
          "USING delta")
spark.sql(f"INSERT INTO {t} VALUES (1, 'NEW'), (2, 'NEW')")
spark.sql(f"UPDATE {t} SET status = 'PAID' WHERE order_id = 1")
try:                                   # a write that fails
    spark.sql(f"INSERT INTO {t} SELECT 3, "
              "CAST(raise_error('bad row') AS STRING)")
except Exception as e:
    print("insert failed with our error:", "bad row" in str(e))

log = sorted(f for f in os.listdir(path + "/_delta_log")
             if f.endswith(".json"))
print(len(log), "log entries; last:", log[-1])
for r in spark.sql(f"DESCRIBE HISTORY {t}") \
              .orderBy("version").collect():
    print(r["version"], r["operation"])
v1 = spark.sql(f"SELECT * FROM {t} VERSION AS OF 1 "
               "ORDER BY order_id").collect()
print("version 1:", [tuple(r) for r in v1])
