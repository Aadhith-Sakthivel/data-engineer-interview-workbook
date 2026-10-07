import os, tempfile
from delta_session import session
spark = session()
path = tempfile.mkdtemp() + "/customers"
t = f"delta.`{path}`"

spark.sql(f"CREATE TABLE {t} (id INT, email STRING) "
          "USING delta")
spark.sql(f"INSERT INTO {t} VALUES (1, 'a@example.com'), "
          "(2, 'b@example.com')")
spark.sql(f"DELETE FROM {t} WHERE id = 2")   # erasure request

dv = spark.sql(f"DESCRIBE HISTORY {t}").where(
    "operation = 'DELETE'").first()["operationMetrics"]
print("deletion vectors used:",
      dv.get("numDeletionVectorsAdded", "0") != "0")
old = spark.sql(f"SELECT count(*) FROM {t} VERSION AS OF 1")
print("current rows:", spark.read.format("delta").load(path)
      .count(), "| version 1 rows:", old.first()[0])

try:
    spark.sql(f"VACUUM {t} RETAIN 0 HOURS")
except Exception as e:
    print("VACUUM RETAIN 0 HOURS rejected:",
          "retention" in str(e).lower())

spark.sql(f"VACUUM {t}")                    # default retention
print("after default VACUUM, version 1 rows:",
      spark.sql(f"SELECT count(*) FROM {t} VERSION AS OF 1")
      .first()[0])
