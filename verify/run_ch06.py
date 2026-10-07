"""Re-run every Chapter 6 query. Usage: python run_ch06.py pg|spark35|spark40"""
import subprocess, sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
from ch06_queries import Q
HERE = os.path.dirname(os.path.abspath(__file__))
DSS = [os.path.join(HERE, "..", "datasets", "shop", f"shop_ch0{i}.sql")
       for i in range(1, 7)]
engine = sys.argv[1]
out = {}
def stmts(text):
    text = "\n".join(l for l in text.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in text.split(";") if s.strip()]
if engine == "pg":
    PSQL = ["psql","-X","-q"]  # uses PGHOST/PGPORT/PGUSER from the environment
    subprocess.run(PSQL+["-c","DROP DATABASE IF EXISTS wb"],check=True)
    subprocess.run(PSQL+["-c","CREATE DATABASE wb"],check=True)
    for DS in DSS:
        r=subprocess.run(PSQL+["-d","wb","-v","ON_ERROR_STOP=1","-f",DS],capture_output=True,text=True)
        assert r.returncode==0, r.stderr
    for k,sql in Q.items():
        if sql.startswith("SPARKONLY:"): out[k]="SKIPPED (Spark-only)"; continue
        if sql.startswith("PG:"): sql=sql.split("|SPARK:")[0][3:]
        r=subprocess.run(PSQL+["-d","wb","-A","-F"," | ","-P","null=NULL","-c",sql],capture_output=True,text=True)
        out[k] = r.stdout.strip() if r.returncode==0 else "ERROR: "+r.stderr.strip().splitlines()[0]
else:
    import tempfile
    from pyspark.sql import SparkSession
    wh = tempfile.mkdtemp()
    spark = (SparkSession.builder.master("local[1]")
             .config("spark.sql.warehouse.dir", wh)
             .config("spark.sql.session.timeZone","UTC")
             .config("spark.ui.enabled","false").config("spark.sql.legacy.createHiveTableByDefault","false").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    for DS in DSS:
        for s in stmts(open(DS).read()):
            spark.sql(s)
    out["_version"]=spark.version
    out["_ansi"]=spark.conf.get("spark.sql.ansi.enabled")
    for k,sql in Q.items():
        if sql.startswith("SPARKONLY:"): sql=sql[10:]
        if sql.startswith("PG:"): sql=sql.split("|SPARK:")[1]
        try:
            df = spark.sql(sql.strip().rstrip(";"))
            rows = df.collect()
            lines=[" | ".join(df.columns)]
            for r in rows:
                lines.append(" | ".join("NULL" if v is None else str(v) for v in r))
            out[k]="\n".join(lines)
        except Exception as e:
            msg=str(e).strip().splitlines()[0]
            out[k]="ERROR: "+msg[:300]
json.dump(out, open(os.path.join(HERE, f"ch06_{engine}.json"),"w"), indent=1)
print("done", engine)
