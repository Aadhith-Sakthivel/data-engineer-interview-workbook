import tempfile, os, datetime as dt
import pyarrow as pa, pyarrow.parquet as pq

def overlapping_groups(path, day):
    """Row groups whose order_date [min, max] holds day."""
    meta = pq.ParquetFile(path).metadata
    hits = 0
    for g in range(meta.num_row_groups):
        s = meta.row_group(g).column(1).statistics
        hits += s.min <= day <= s.max
    return hits, meta.num_row_groups

start = dt.date(2026, 3, 1)
rows = [(i, start + dt.timedelta(days=(i * 11) % 28))
        for i in range(8_000)]          # dates arrive shuffled
tmp = tempfile.mkdtemp()
for name, data in [("unsorted", rows),
                   ("sorted", sorted(rows,
                                     key=lambda r: r[1]))]:
    t = pa.table({"order_id": [r[0] for r in data],
                  "order_date": [r[1] for r in data]})
    path = os.path.join(tmp, name + ".parquet")
    pq.write_table(t, path, row_group_size=1_000)
    hits, total = overlapping_groups(path, dt.date(2026, 3, 10))
    print(f"{name:8} row groups to read for 2026-03-10: "
          f"{hits} of {total}")

t = pa.table({"order_id": [1, 2, 3],
              "country": ["IN", "SG", "IN"]})
root = os.path.join(tmp, "by_country")
pq.write_to_dataset(t, root, partition_cols=["country"])
for d in sorted(os.listdir(root)):
    print(d, len(os.listdir(os.path.join(root, d))), "file")
