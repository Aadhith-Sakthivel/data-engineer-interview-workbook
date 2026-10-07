import tempfile, logging
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import EqualTo

class Retries(logging.Handler):        # counts retry warnings
    n = 0
    def emit(self, record):
        Retries.n += 1
logging.getLogger("pyiceberg.table").addHandler(Retries())

tmp = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{tmp}/catalog.db",
                 warehouse=f"file://{tmp}/warehouse")
cat.create_namespace("shop")

def rows(ids, status):
    return pa.table({"order_id": pa.array(ids, pa.int64()),
                     "status": pa.array([status] * len(ids),
                                        pa.string())})

cat.create_table("shop.orders", schema=rows([1], "").schema)

# Case 1: two appends from the same base version
a = cat.load_table("shop.orders")
b = cat.load_table("shop.orders")
a.append(rows([1, 2], "NEW"))           # a commits first
b.append(rows([3], "NEW"))              # b's base is stale
print("appends: retries", Retries.n, "| b builds on a:",
      b.current_snapshot().parent_snapshot_id
      == a.current_snapshot().snapshot_id)

# Case 2: a deletes order 1; b, from the old base, rewrites it
a = cat.load_table("shop.orders")
b = cat.load_table("shop.orders")
a.delete(EqualTo("order_id", 1))
try:
    b.overwrite(rows([1], "PAID"),
                overwrite_filter=EqualTo("order_id", 1))
except Exception as e:
    print("conflicting rewrite rejected:", type(e).__name__)

final = cat.load_table("shop.orders").scan().to_arrow()
print("rows:", sorted(zip(*final.to_pydict().values())))
