import tempfile, logging
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.types import StringType
logging.disable(logging.WARNING)

tmp = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{tmp}/catalog.db",
                 warehouse=f"file://{tmp}/warehouse")
cat.create_namespace("shop")
old = pa.table({"order_id": pa.array([1, 2], pa.int64()),
                "status": pa.array(["NEW", "PAID"],
                                   pa.string())})
t = cat.create_table("shop.orders", schema=old.schema)
t.append(old)                  # data files use the old schema

with t.update_schema() as u:           # metadata-only changes
    u.rename_column("status", "order_status")
    u.add_column("channel", StringType())
print(t.schema())

new = pa.table({"order_id": pa.array([3], pa.int64()),
                "order_status": pa.array(["NEW"], pa.string()),
                "channel": pa.array(["app"], pa.string())})
t.append(new)
for row in t.scan().to_arrow().sort_by("order_id").to_pylist():
    print(row)
