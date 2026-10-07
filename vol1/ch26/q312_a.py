import io, json, sqlite3
from confluent_kafka import Producer
from fastavro import (parse_schema, schemaless_reader,
                      schemaless_writer)
from kx import B, consumer, new_topic, take

F = [{"name": "id", "type": "string"},
     {"name": "amt", "type": "int"}]
PAY = {"type": "record", "name": "Pay"}
V1 = parse_schema({**PAY, "fields": F})
V2 = parse_schema({**PAY, "fields": F + [{"name": "channel",
                   "type": "string", "default": "web"}]})
WRITERS = {"1": V1, "2": V2}           # stand-in for a registry
src, out = new_topic("q312-in", 1), new_topic("q312-out", 1)

p = Producer({"bootstrap.servers": B})
for v, rec in [("1", {"id": "p1", "amt": 5}),
               ("1", {"id": "p2", "amt": 7}),
               ("2", {"id": "p3", "amt": 9, "channel": "app"}),
               ("2", {"id": "p4", "amt": 4, "channel": "pos"})]:
    buf = io.BytesIO(); schemaless_writer(buf, WRITERS[v], rec)
    p.produce(src, value=buf.getvalue(), headers={"v": v})
p.flush(10)

def process(crash):                    # transactional step
    c = consumer("q312-proc", src)
    tp = Producer({"bootstrap.servers": B,
                   "transactional.id": "q312-proc"})
    tp.init_transactions(); tp.begin_transaction()
    for m in take(c, 4):               # reader schema: V2
        writer = WRITERS[dict(m.headers())["v"].decode()]
        ev = schemaless_reader(io.BytesIO(m.value()), writer,
                               V2)
        tp.produce(out, key=ev["id"], value=json.dumps(ev))
    if crash:
        tp.abort_transaction(); c.close(); return "aborted"
    tp.send_offsets_to_transaction(c.position(c.assignment()),
                                   c.consumer_group_metadata())
    tp.commit_transaction(); c.close(); return "committed"

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE pay (id TEXT PRIMARY KEY, amt INT,"
           " ch TEXT)")

def sink(fail_after=None):     # idempotent external write
    c, applied = consumer("q312-sink", out), 0
    batch = take(c, 4)
    for i, m in enumerate(batch):
        if i == fail_after:
            c.close(); return f"failed; new rows: {applied}"
        e = json.loads(m.value())
        with db:
            applied += db.execute(
                "INSERT OR IGNORE INTO pay VALUES (?, ?, ?)",
                (e["id"], e["amt"], e["channel"])).rowcount
        if i == 1:                     # commit after 2 records
            c.commit(message=m, asynchronous=False)
    if batch:
        c.commit(message=m, asynchronous=False)
    c.close()
    return f"read {len(batch)}, new rows: {applied}"

print("processor:", process(crash=True), "then",
      process(crash=False))
print("sink:", sink(fail_after=3), "| then", sink())
print(" | ".join(" ".join(map(str, r)) for r in
                 db.execute("SELECT * FROM pay ORDER BY id")))
