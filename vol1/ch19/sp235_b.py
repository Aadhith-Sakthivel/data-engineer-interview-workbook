import tempfile
from delta_session import session
spark = session()
t = f"delta.`{tempfile.mkdtemp()}/orders`"
spark.sql(f"CREATE TABLE {t} (order_id INT, status STRING) "
          "USING delta")
spark.sql(f"INSERT INTO {t} VALUES (1, 'NEW')")

def rename():
    spark.sql(f"ALTER TABLE {t} RENAME COLUMN status "
              "TO order_status")

try:
    rename()
except Exception as e:
    print("rename without column mapping rejected:",
          "column mapping" in str(e).lower())

spark.sql(f"ALTER TABLE {t} SET TBLPROPERTIES ("
          "'delta.columnMapping.mode' = 'name', "
          "'delta.minReaderVersion' = '2', "
          "'delta.minWriterVersion' = '5')")
rename()
print(spark.sql(f"SELECT * FROM {t}").collect())
