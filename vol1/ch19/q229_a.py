import tempfile, os
import pyarrow as pa, pyarrow.parquet as pq

n = 10_000
table = pa.table({
    "order_id": pa.array(range(1, n + 1), pa.int64()),
    "country": pa.array([["IN", "SG", "GB", "AE"][i % 4]
                         for i in range(n)]),
    "amount": pa.array([(i * 37) % 5000 / 4 + 0.25
                        for i in range(n)]),
})
path = os.path.join(tempfile.mkdtemp(), "orders.parquet")
pq.write_table(table, path, row_group_size=2_500)

meta = pq.ParquetFile(path).metadata
print("rows:", meta.num_rows,
      "row groups:", meta.num_row_groups)
print(meta.schema.to_arrow_schema())
rg = meta.row_group(0)
for c in range(rg.num_columns):
    col = rg.column(c)
    s = col.statistics
    print(f"rg0 {col.path_in_schema:9} min={s.min!s:5} "
          f"max={s.max!s:7} nulls={s.null_count}")

only = pq.read_table(path, columns=["amount"])
print("read columns:", only.column_names, only.num_rows)
