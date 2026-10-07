import sys, os, json, subprocess, importlib, tempfile, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
DS = os.path.join(HERE, "..", "datasets", "shop")
eng=sys.argv[1]
ALL=sorted(glob.glob(os.path.join(DS,"shop_ch0[0-9].sql")))+[os.path.join(DS,"shop_ch08_"+("postgres" if eng=="pg" else "spark")+".sql")]
def stmts(t):
    t="\n".join(l for l in t.splitlines() if not l.strip().startswith("--"))
    return [x.strip() for x in t.split(";") if x.strip()]
res={}
if eng=="pg":
    P=["psql","-X","-q"]  # uses PGHOST/PGPORT/PGUSER
    subprocess.run(P+["-c","DROP DATABASE IF EXISTS reg"],capture_output=True); subprocess.run(P+["-c","CREATE DATABASE reg"],check=True)
    for f in ALL: subprocess.run(P+["-d","reg","-v","ON_ERROR_STOP=1","-f",f],check=True,capture_output=True)
    run=lambda q: (lambda r: r.stdout.strip() if r.returncode==0 else "ERROR: "+r.stderr.strip().splitlines()[0])(subprocess.run(P+["-d","reg","-A","-F"," | ","-P","null=NULL","-c",q],capture_output=True,text=True))
else:
    from pyspark.sql import SparkSession
    s=(SparkSession.builder.master("local[1]").config("spark.sql.warehouse.dir",tempfile.mkdtemp()).config("spark.sql.session.timeZone","UTC")
       .config("spark.ui.enabled","false").config("spark.sql.legacy.createHiveTableByDefault","false").getOrCreate()); s.sparkContext.setLogLevel("OFF")
    for f in ALL:
        for st in stmts(open(f).read()): s.sql(st)
    def run(q):
        try:
            df=s.sql(q.strip().rstrip(";")); rows=df.collect()
            return "\n".join([" | ".join(df.columns)]+[" | ".join("NULL" if v is None else str(v) for v in r) for r in rows])
        except Exception as e: return "ERROR: "+str(e).strip().splitlines()[0][:300]
for ch in ["01","02","03","04","05","06"]:  # Ch7 is DML: see run_ch07 regression
    Q=importlib.import_module(f"ch{ch}_queries").Q
    ref=json.load(open(f"ch{ch}_{ 'pg' if eng=='pg' else eng}.json"))
    diffs=[]
    for k,q in Q.items():
        if q.startswith("PG:"): q=q[3:].split("|SPARK:")[0 if eng=="pg" else 1]
        if q.startswith("SPARKONLY:"): continue
        out=run(q)
        if out!=ref.get(k): diffs.append(k)
    print(eng,"ch"+ch,"queries",len(Q),"diffs",diffs)
