"""Run Chapter 26 examples on a fresh 3-node Kafka 4.3.1 cluster for
each Python version; record stdout (librdkafka log lines, which start
with '%' on stderr, are dropped). Usage: run_ch25.py"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
ORDER = ["q306_a", "q307_a", "q308_a", "q309_a", "q310_a",
         "q311_a", "q312_a", "tests_ch26"]

def sh(cmd):
    return subprocess.run(["bash", "-c", cmd], cwd=HERE, env=env,
                          capture_output=True, text=True, timeout=600)

res = {}
for py in ["python3.11", "python3.12", "python3.13"]:
    sh("./cluster.sh stop; sleep 3; ./cluster.sh format; "
       "./cluster.sh start; sleep 25")
    ver = sh(f"{py} -c 'import sys,confluent_kafka as c;"
             f"print(sys.version.split()[0], c.version()[0],"
             f" c.libversion()[0])'").stdout.strip()
    out = {"_version": ver}
    for step in ORDER:
        if step == "STOP3":
            sh("./cluster.sh stopnode 3; sleep 15"); continue
        if step == "START3":
            sh("./cluster.sh startnode 3; sleep 25"); continue
        r = sh(f"{py} {step}.py")
        out[step] = {"rc": r.returncode, "out": r.stdout.rstrip(),
                     "err": [l for l in r.stderr.splitlines()
                             if not l.startswith("%")][:5]}
        print(py, step, r.returncode, r.stdout.strip()[:100]
              .replace("\n", " / "), flush=True)
    res[py] = out
sh("./cluster.sh stop")
json.dump(res, open(os.path.join(HERE, "ch26_runs.json"), "w"),
          indent=1)
base = res["python3.11"]
for py, out in res.items():
    diffs = [k for k in base if not k.startswith("_")
             and base[k] != out[k]]
    print(py, out["_version"], "diffs vs 3.11:", diffs)
