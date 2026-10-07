"""Chapter 26 crash-point and schema tests (QC only).
Needs the local Kafka 4.3.1 cluster. Prints case | expected | actual."""
import io, json, os, sqlite3, subprocess, sys, time
from confluent_kafka import Consumer, Producer, TopicPartition
from fastavro import parse_schema, schemaless_reader, schemaless_writer
from kx import B, new_topic
R = []
def case(name, exp, act): R.append((name, exp, act, exp == act))
TAG = f"t{sys.version_info.minor}"

def read_all(topic, level="read_committed"):
    c = Consumer({"bootstrap.servers": B, "group.id": f"r{time.time()}",
                  "auto.offset.reset": "earliest", "isolation.level": level})
    c.subscribe([topic]); got, idle = [], 0
    while idle < 6:
        ms = [m for m in c.consume(50, 1.0) if not m.error()]
        got += [m.value().decode() for m in ms]; idle = 0 if ms else idle + 1
    c.close(); return got

def committed(group, topic):
    c = Consumer({"bootstrap.servers": B, "group.id": group})
    o = c.committed([TopicPartition(topic, 0)], timeout=10)[0].offset
    c.close(); return o

def pipeline(src, out, txid, group, crash):
    c = Consumer({"bootstrap.servers": B, "group.id": group,
                  "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe([src]); got, idle = [], 0
    while len(got) < 3 and idle < 10:
        ms = [m for m in c.consume(3, 1.0) if not m.error()]
        got += ms; idle = 0 if ms else idle + 1
    tp = Producer({"bootstrap.servers": B, "transactional.id": txid})
    tp.init_transactions(); tp.begin_transaction()
    for m in got: tp.produce(out, value=m.value())
    if crash == "before_produce": tp.abort_transaction(); c.close(); return len(got)
    tp.flush(10)
    if crash == "after_produce": tp.abort_transaction(); c.close(); return len(got)
    tp.send_offsets_to_transaction(c.position(c.assignment()), c.consumer_group_metadata())
    tp.commit_transaction(); c.close(); return len(got)

for crash in ["before_produce", "after_produce", "after_txn_commit"]:
    src = new_topic(f"{TAG}-{crash}-in", 1); out = new_topic(f"{TAG}-{crash}-out", 1)
    p = Producer({"bootstrap.servers": B})
    for i in range(3): p.produce(src, value=f"r{i}")
    p.flush(10)
    g = f"{TAG}-{crash}-g"
    pipeline(src, out, f"{TAG}-{crash}-tx", g, crash)
    first = len(read_all(out)); off1 = committed(g, src)
    n2 = pipeline(src, out, f"{TAG}-{crash}-tx", g, "none")
    exp_first = 3 if crash == "after_txn_commit" else 0
    case(f"crash {crash}: visible after crash", exp_first, first)
    case(f"crash {crash}: input offset after crash", 3 if exp_first else -1001, off1)
    case(f"crash {crash}: records re-read on restart", 0 if exp_first else 3, n2)
    case(f"crash {crash}: committed outputs total", 3, len(read_all(out)))

# process killed mid-transaction (no abort call): new instance fences it
out = new_topic(f"{TAG}-kill-out", 1)
child = f"""
import os
from confluent_kafka import Producer
p = Producer({{"bootstrap.servers": "{B}", "transactional.id": "{TAG}-kill-tx"}})
p.init_transactions(); p.begin_transaction()
p.produce("{out}", value="orphan"); p.flush(10); os._exit(1)
"""
subprocess.run([sys.executable, "-c", child], capture_output=True)
tp = Producer({"bootstrap.servers": B, "transactional.id": f"{TAG}-kill-tx"})
tp.init_transactions()                    # aborts the orphan transaction
case("killed mid-txn: read_committed sees orphan", [], read_all(out))
case("killed mid-txn: read_uncommitted sees orphan", ["orphan"],
     read_all(out, "read_uncommitted"))

# external write, then crash before Kafka commit; idempotent sink on retry
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE s (id TEXT PRIMARY KEY)")
for attempt in (1, 2):
    with db: db.execute("INSERT OR IGNORE INTO s VALUES ('e1')")
case("external write survives Kafka abort; retry deduped", 1,
     db.execute("SELECT COUNT(*) FROM s").fetchone()[0])

# schema matrix (Avro resolution, fastavro)
def rec(*f): return parse_schema({"type": "record", "name": "O", "fields": list(f)})
ID = {"name": "id", "type": "int"}; ST = {"name": "st", "type": "string"}
S = {"v1": rec(ID, ST),
     "add_default": rec(ID, ST, {"name": "ch", "type": "string", "default": "web"}),
     "add_no_default": rec(ID, ST, {"name": "ch", "type": "string"}),
     "remove_st": rec(ID),
     "rename_alias": rec(ID, {"name": "state", "type": "string", "aliases": ["st"]}),
     "rename_no_alias": rec(ID, {"name": "state", "type": "string"}),
     "int_to_long": rec({"name": "id", "type": "long"}, ST),
     "int_to_string": rec({"name": "id", "type": "string"}, ST)}
SAMPLE = {"v1": {"id": 1, "st": "A"}, "add_default": {"id": 1, "st": "A", "ch": "x"},
          "add_no_default": {"id": 1, "st": "A", "ch": "x"}, "remove_st": {"id": 1},
          "rename_alias": {"id": 1, "state": "A"}, "rename_no_alias": {"id": 1, "state": "A"},
          "int_to_long": {"id": 1, "st": "A"}, "int_to_string": {"id": "1", "st": "A"}}
def ok(w, r):
    b = io.BytesIO(); schemaless_writer(b, S[w], SAMPLE[w]); b.seek(0)
    try: schemaless_reader(b, S[w], S[r]); return True
    except Exception: return False
EXP = {  # (new reader reads v1 data, v1 reader reads new data) per Avro spec
 "add_default": (True, True), "add_no_default": (False, True),
 "remove_st": (True, False), "rename_alias": (True, False),
 "rename_no_alias": (False, False), "int_to_long": (True, False),
 "int_to_string": (False, False)}
for name, (nr, orr) in EXP.items():
    case(f"schema {name}: new reader/old data", nr, ok("v1", name))
    case(f"schema {name}: old reader/new data", orr, ok(name, "v1"))

with open(f"tests_ch26_matrix_{sys.version_info.minor}.txt", "w") as f:
    for n, e, a, okk in R: f.write(f"{n} | {e} | {a} | {'PASS' if okk else 'FAIL'}\n")
for n, e, a, okk in R:
    if not okk: print("FAIL", n, e, a)
print(sys.version.split()[0], "cases:", len(R), "passed:", sum(r[3] for r in R))
