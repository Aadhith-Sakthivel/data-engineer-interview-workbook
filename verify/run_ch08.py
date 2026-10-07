"""Chapter 8 harness. Usage: run_ch08.py pg|spark35|spark40 [module]
Loads shop_ch01..ch08 plus the engine-specific ch08 file once,
then runs every entry of Q (from ch08_queries, or the module
named) and writes ch08_<engine>.json.
Entry prefixes: "PG:...|SPARK:..." variants, "SPARKONLY:",
"PGONLY:". An entry may hold several statements separated by
';' on their own line ends; the output of the LAST statement is
recorded (PostgreSQL: psql prints every statement's output).
"""
import subprocess, sys, os, json, re, tempfile, importlib
sys.path.insert(0, os.path.dirname(__file__))
engine = sys.argv[1]
modname = sys.argv[2] if len(sys.argv) > 2 else "ch08_queries"
Q = importlib.import_module(modname).Q
D = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "..", "datasets", "shop") + os.sep
BASE = [D + f"shop_ch0{i}.sql" for i in range(1, 9)]
EXTRA = D + ("shop_ch08_postgres.sql" if engine == "pg"
             else "shop_ch08_spark.sql")

def stmts(text):
    text = "\n".join(l for l in text.splitlines()
                     if not l.strip().startswith("--"))
    return [s.strip() for s in text.split(";") if s.strip()]

def variant(sql):
    sql = sql.strip()
    if sql.startswith("SPARKMETRICS:"):
        return None if engine == "pg" else sql
    if sql.startswith("SPARKONLY:"):
        return None if engine == "pg" else sql[10:]
    if sql.startswith("PGONLY:"):
        return sql[7:] if engine == "pg" else None
    if sql.startswith("PG:"):
        a, b = sql[3:].split("|SPARK:")
        return a if engine == "pg" else b
    return sql

out = {}
if engine == "pg":
    P = ["psql", "-X", "-q"]  # uses PGHOST/PGPORT/PGUSER
    subprocess.run(P + ["-c", "DROP DATABASE IF EXISTS wb8"], check=True)
    subprocess.run(P + ["-c", "CREATE DATABASE wb8"], check=True)
    for f in BASE + [EXTRA]:
        r = subprocess.run(P + ["-d", "wb8", "-v", "ON_ERROR_STOP=1",
                                "-f", f], capture_output=True, text=True)
        assert r.returncode == 0, (f, r.stderr)
    v = subprocess.run(P + ["-d", "wb8", "-Atc", "SHOW server_version"],
                       capture_output=True, text=True).stdout.strip()
    out["_version"] = "PostgreSQL " + v
    for k, sql in Q.items():
        sql = variant(sql)
        if sql is None:
            out[k] = "SKIPPED (Spark-only)"; continue
        r = subprocess.run(P + ["-d", "wb8", "-A", "-F", " | ", "-P",
                                "null=NULL", "-c", sql],
                           capture_output=True, text=True)
        err = [l for l in r.stderr.splitlines() if l.startswith("ERROR")]
        out[k] = r.stdout.strip() if not err else "ERROR: " + err[0]
else:
    from pyspark.sql import SparkSession
    spark = (SparkSession.builder.master("local[1]")
             .config("spark.ui.enabled", "false")
             .config("spark.ui.showConsoleProgress", "false")
             .config("spark.sql.session.timeZone", "UTC")
             .config("spark.sql.legacy.createHiveTableByDefault", "false")
             .config("spark.sql.warehouse.dir", tempfile.mkdtemp())
             .getOrCreate())
    spark.sparkContext.setLogLevel("OFF")
    for f in BASE + [EXTRA]:
        for s in stmts(open(f).read()):
            spark.sql(s)
    out["_version"] = "Spark " + spark.version
    out["_ansi"] = spark.conf.get("spark.sql.ansi.enabled")
    defaults = {}
    for k, sql in Q.items():
        sql = variant(sql)
        if sql is None:
            out[k] = "SKIPPED (PostgreSQL-only)"; continue
        if sql.startswith("SPARKMETRICS:"):
            spark.conf.set("spark.sql.adaptive.enabled", "false")
            try:
                df = spark.sql(sql[13:].strip().rstrip(";"))
                df.collect()
                plan = df._jdf.queryExecution().executedPlan()
                lines = ["scan | files_read | partitions_read | rows_output"]
                it = plan.collectLeaves().iterator()
                while it.hasNext():
                    n = it.next(); m = n.metrics()
                    g = lambda key: (str(m.get(key).get().value())
                                     if m.get(key).isDefined() else "n/a")
                    lines.append(" | ".join([n.nodeName().replace(
                        "Scan parquet spark_catalog.", ""), g("numFiles"),
                        g("numPartitions"), g("numOutputRows")]))
                o = "\n".join(lines)
            except Exception as e:
                o = "ERROR: " + str(e).strip().splitlines()[0][:300]
            spark.conf.unset("spark.sql.adaptive.enabled")
            out[k] = o
            continue
        parts = stmts(sql)
        try:
            for p in parts:
                df = spark.sql(p)
                rows = df.collect()
            if df.columns == ["plan"]:
                o = rows[0][0].strip()
            else:
                lines = [" | ".join(df.columns)]
                for r in rows:
                    lines.append(" | ".join(
                        "NULL" if v is None else str(v) for v in r))
                o = "\n".join(lines)
        except Exception as e:
            o = "ERROR: " + str(e).strip().splitlines()[0][:300]
        # undo any SET made by this entry
        for p in parts:
            m = re.match(r"(?i)SET\s+([\w.]+)\s*=", p)
            if m:
                spark.conf.unset(m.group(1))
        out[k] = o
json.dump(out, open(os.path.dirname(os.path.abspath(__file__))
                    + f"/{modname.replace('_queries', '')}_{engine}.json",
                    "w"), indent=1)
print("done", engine)
