"""Chapter 7 harness. Usage: run_ch07.py pg|spark35|spark40
Each test in ch07_queries.T starts from a fresh copy of the
Chapter 7 tables and shop.load_audit, then runs its steps.
Spark runs with Delta Lake and spark.sql.sources.default=delta.
"""
import subprocess, sys, os, json, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from ch07_queries import S, T
D = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "..", "datasets", "shop") + os.sep
BASE = [D + f"shop_ch0{i}.sql" for i in range(1, 7)]
CH07 = D + "shop_ch07.sql"
CH04 = D + "shop_ch04.sql"
engine = sys.argv[1]
only = sys.argv[2:]  # optional test names

def stmts(text):
    text = "\n".join(l for l in text.splitlines()
                     if not l.strip().startswith("--"))
    return [s.strip() for s in text.split(";") if s.strip()]

def variant(sql, eng):
    sql = sql.strip()
    if sql.startswith("SPARKONLY:"):
        return None if eng == "pg" else sql[10:]
    if sql.startswith("PGONLY:"):
        return sql[7:] if eng == "pg" else None
    if sql.startswith("PG:"):
        a, b = sql[3:].split("|SPARK:")
        return a if eng == "pg" else b
    return sql

out = {}
if engine == "pg":
    P = ["psql", "-X", "-q"]  # uses PGHOST/PGPORT/PGUSER
    subprocess.run(P + ["-c", "DROP DATABASE IF EXISTS wb7base"], check=True)
    subprocess.run(P + ["-c", "CREATE DATABASE wb7base"], check=True)
    for f in BASE:
        r = subprocess.run(P + ["-d", "wb7base", "-v", "ON_ERROR_STOP=1",
                                "-f", f], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    ver = subprocess.run(P + ["-d", "wb7base", "-Atc", "SHOW server_version"],
                         capture_output=True, text=True).stdout.strip()
    out["_version"] = "PostgreSQL " + ver
    for t, steps in T.items():
        if only and t not in only: continue
        subprocess.run(P + ["-c", "DROP DATABASE IF EXISTS wb7t"], check=True)
        subprocess.run(P + ["-c", "CREATE DATABASE wb7t TEMPLATE wb7base"],
                       check=True)
        r = subprocess.run(P + ["-d", "wb7t", "-v", "ON_ERROR_STOP=1",
                                "-f", CH07], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        res = []
        for st in steps:
            sql = variant(S[st], "pg")
            if sql is None:
                res.append([st, "SKIPPED (Spark-only)"]); continue
            r = subprocess.run(["psql", "-X", "-d", "wb7t", "-A", "-F",
                                " | ", "-P", "null=NULL", "-c", sql],
                               capture_output=True, text=True)
            if r.returncode == 0 and "ERROR" not in r.stderr:
                o = r.stdout.strip()
            else:
                o = "ERROR: " + r.stderr.strip().splitlines()[0]
            res.append([st, o])
        out[t] = res
else:
    from pyspark.sql import SparkSession
    from delta import configure_spark_with_delta_pip
    b = (SparkSession.builder.master("local[1]")
         .config("spark.ui.enabled", "false")
         .config("spark.ui.showConsoleProgress", "false")
         .config("spark.sql.extensions",
                 "io.delta.sql.DeltaSparkSessionExtension")
         .config("spark.sql.catalog.spark_catalog",
                 "org.apache.spark.sql.delta.catalog.DeltaCatalog")
         .config("spark.sql.sources.default", "delta")
         .config("spark.sql.session.timeZone", "UTC")
         .config("spark.sql.legacy.createHiveTableByDefault", "false")
         .config("spark.sql.warehouse.dir", tempfile.mkdtemp()))
    spark = configure_spark_with_delta_pip(b).getOrCreate()
    spark.sparkContext.setLogLevel("OFF")
    for f in BASE:
        for s in stmts(open(f).read()):
            spark.sql(s)
    import delta
    out["_version"] = f"Spark {spark.version}"
    out["_ansi"] = spark.conf.get("spark.sql.ansi.enabled")
    NEW = ["order_landing", "order_feed", "order_feed_hist", "dw_orders",
           "dim_customer", "customer_snapshot", "order_batch",
           "pq_orders", "load_audit"]
    for t, steps in T.items():
        if only and t not in only: continue
        for n in NEW:
            spark.sql(f"DROP TABLE IF EXISTS shop.{n}")
        for f in (CH04, CH07):
            for s in stmts(open(f).read()):
                spark.sql(s)
        res = []
        for st in steps:
            sql = variant(S[st], "spark")
            if sql is None:
                res.append([st, "SKIPPED (PostgreSQL-only)"]); continue
            try:
                df = spark.sql(sql.strip().rstrip(";"))
                rows = df.collect()
                if df.columns and df.columns[0] == "num_affected_rows":
                    o = "DML " + " ".join(f"{c}={v}" for c, v in
                                          zip(df.columns, rows[0]))
                elif not df.columns:
                    o = "OK"
                else:
                    lines = [" | ".join(df.columns)]
                    for r in rows:
                        lines.append(" | ".join(
                            "NULL" if v is None else str(v) for v in r))
                    o = "\n".join(lines)
            except Exception as e:
                o = "ERROR: " + str(e).strip().splitlines()[0][:300]
            res.append([st, o])
        out[t] = res
name = {"pg": "pg", "spark35": "spark35", "spark40": "spark40"}[engine]
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                  f"ch07_{name}.json")
if only and os.path.exists(fn):
    old = json.load(open(fn)); old.update(out); out = old
json.dump(out, open(fn, "w"), indent=1)
print("done", engine)
