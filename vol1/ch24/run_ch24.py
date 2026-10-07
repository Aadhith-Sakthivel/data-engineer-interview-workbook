"""Run Chapter 24 steps on a freshly formatted 3-node KRaft cluster.
Usage: run_ch24.py OUT.json   (Kafka 4.3.1, localhost, combined mode)
Normalizes only: topic IDs and record timestamps (printed as <ts>).
"""
import json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from steps import STEPS
K = os.environ.get("KAFKA_HOME")
if not K or not os.path.isfile(os.path.join(K, "bin", "kafka-topics.sh")):
    sys.exit("Set KAFKA_HOME to your Apache Kafka 4.3.1 directory "
             "(the one containing bin/kafka-topics.sh).")
env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
env["PATH"] = f"{K}/bin:{HERE}:" + env["PATH"]
env["B"] = "localhost:19092"
env["KAFKA_HEAP_OPTS"] = "-Xmx256m"

def sh(cmd, timeout=240):
    r = subprocess.run(["bash", "-c", cmd], env=env, timeout=timeout,
                       capture_output=True, text=True)
    return r.stdout, r.stderr

sh("cluster.sh stop; sleep 3; cluster.sh format; cluster.sh start")
for _ in range(60):
    o, _e = sh("kafka-metadata-quorum.sh --bootstrap-server $B "
               "describe --status 2>/dev/null | grep -c LeaderId")
    if o.strip() == "1": break
    time.sleep(2)
time.sleep(5)
out = {"_version": sh("kafka-topics.sh --version")[0].strip()}
for name, cmd, hidden in STEPS:
    if hidden: sh(hidden)
    o, e = sh(cmd)
    o = re.sub(r"CreateTime:\d+", "CreateTime:<ts>", o)
    o = re.sub(r"TopicId: \S+", "TopicId: <id>", o)
    out[name] = {"out": o.rstrip("\n"),
                 "err": [l for l in e.splitlines()
                         if "ERROR" in l or "Exception" in l][:5]}
    print(name, "|", o.strip().replace("\n", " / ")[:150])
sh("cluster.sh stop")
json.dump(out, open(sys.argv[1], "w"), indent=1)
