import os, sqlite3, tempfile, time

rows = [(i, f"c{i % 50}", i * 0.5) for i in range(2_000)]

def load(per_row_commit):
    path = os.path.join(tempfile.mkdtemp(), "t.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE t (id INT, cust TEXT, amt REAL)")
    start = time.perf_counter()
    if per_row_commit:
        for r in rows:              # one statement + commit
            con.execute("INSERT INTO t VALUES (?, ?, ?)", r)
            con.commit()
    else:                                # one batch, one commit
        con.executemany("INSERT INTO t VALUES (?, ?, ?)", rows)
        con.commit()
    elapsed = time.perf_counter() - start
    n = con.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    con.close()
    return elapsed, n

slow, n1 = load(per_row_commit=True)
fast, n2 = load(per_row_commit=False)
print("rows loaded:", n1, n2)
print("batched load > 10x faster:", slow / fast > 10)
