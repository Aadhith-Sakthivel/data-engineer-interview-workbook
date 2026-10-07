"""Run Chapter 27 steps on a fresh 3-node Kafka 4.3.1 cluster with one
distributed Connect worker. Usage: run_ch27.py OUT.json
Normalizes nothing; prints exactly what each command printed."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from steps import STEPS
K = os.environ.get("KAFKA_HOME")
if not K or not os.path.isfile(os.path.join(K, "bin", "kafka-topics.sh")):
    sys.exit("Set KAFKA_HOME to your Apache Kafka 4.3.1 directory "
             "(the one containing bin/kafka-topics.sh).")
env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
env.update(PATH=f"{K}/bin:{HERE}:" + env["PATH"], B="localhost:19092",
           C="localhost:8083", D="/tmp/c27/data", LOGS="/tmp/c27/log",
           LOG_DIR="/tmp/c27/log", KAFKA_HEAP_OPTS="-Xmx512m")
WORK = "/tmp/c27/work"

def sh(cmd, timeout=300):
    r = subprocess.run(["bash", "-c", cmd], env=env, cwd=WORK,
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout, r.stderr

subprocess.run(["bash", "-c", "pkill -f [C]onnectDistributed; sleep 2; "
                f"{HERE}/cluster.sh stop; sleep 3; rm -rf /tmp/c27; "
                "mkdir -p /tmp/c27/data /tmp/c27/log /tmp/c27/work; "
                f"{HERE}/cluster.sh format; {HERE}/cluster.sh start; sleep 25"],
               env=env, capture_output=True)
# Copy the worker config, expanding ${KAFKA_HOME} in plugin.path.
with open(f"{HERE}/connect.properties") as src, \
        open(os.path.join(WORK, "connect.properties"), "w") as dst:
    dst.write(src.read().replace("${KAFKA_HOME}", K))
out = {}
for name, cmd, hidden in STEPS:
    if hidden: sh(hidden)
    o, e = sh(cmd)
    out[name] = {"out": o.rstrip("\n"), "err": e.strip().splitlines()[:3]}
    print(name, "|", o.strip().replace("\n", " / ")[:160], flush=True)
sh("pkill -f [C]onnectDistributed; sleep 3")
subprocess.run(["bash", "-c", f"{HERE}/cluster.sh stop"], env=env)
json.dump(out, open(sys.argv[1], "w"), indent=1)
