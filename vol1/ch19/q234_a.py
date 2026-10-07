import tempfile, logging
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
logging.disable(logging.WARNING)

tmp = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{tmp}/catalog.db",
                 warehouse=f"file://{tmp}/warehouse")
cat.create_namespace("shop")

def batch(ids, status):
    return pa.table({"order_id": pa.array(ids, pa.int64()),
                     "status": pa.array([status] * len(ids),
                                        pa.string())})

t = cat.create_table("shop.orders", schema=batch([], "").schema)
t.append(batch([1, 2], "NEW"))                     # snapshot 1
first = t.current_snapshot().snapshot_id
t.append(batch([3], "NEW"))                        # snapshot 2
t.overwrite(batch([1, 2, 3], "PAID"))              # snapshot 3+

print("snapshots:", [s.summary.operation.value
                     for s in t.snapshots()])
def rows(scan):
    tbl = scan.to_arrow().sort_by("order_id")
    return list(zip(*tbl.to_pydict().values()))

print("now:     ", rows(t.scan()))
print("at first:", rows(t.scan(snapshot_id=first)))
