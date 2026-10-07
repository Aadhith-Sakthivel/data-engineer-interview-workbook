import json, sqlite3
from confluent_kafka import Producer
from kx import B, consumer, new_topic, take

out = new_topic("q309-events", partitions=1)
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE payments (id TEXT PRIMARY KEY, amount INT);
CREATE TABLE outbox (id TEXT PRIMARY KEY, body TEXT,
                     sent INT DEFAULT 0);""")

# 1. A database write inside a Kafka transaction is not undone.
tp = Producer({"bootstrap.servers": B,
               "transactional.id": "q309-app"})
tp.init_transactions(); tp.begin_transaction()
tp.produce(out, value="pay-1")
with db:
    db.execute("INSERT INTO payments VALUES ('pay-1', 100)")
tp.abort_transaction()                 # Kafka side rolls back
print("db rows after Kafka abort:",
      db.execute("SELECT COUNT(*) FROM payments").fetchone()[0])

# 2. Outbox: the event row commits with the business row.
with db:
    db.execute("INSERT INTO payments VALUES ('pay-2', 250)")
    body = json.dumps({"id": "pay-2", "amt": 250})
    db.execute("INSERT INTO outbox (id, body) VALUES (?, ?)",
               ("pay-2", body))

def relay(crash_before_mark=False):    # publishes unsent rows
    p = Producer({"bootstrap.servers": B,
                  "enable.idempotence": True})
    ok = []                            # delivered ids only
    for oid, body in db.execute(
            "SELECT id, body FROM outbox WHERE sent = 0"):
        p.produce(out, key=oid, value=body, on_delivery=lambda
                  e, m: e or ok.append(m.key().decode()))
    p.flush(10)
    if not crash_before_mark:
        with db:
            db.executemany("UPDATE outbox SET sent = 1 "
                           "WHERE id = ?", [(i,) for i in ok])

relay(crash_before_mark=True)          # published, not marked
relay()                         # restart: publishes again
c = consumer("q309", out)
seen = [m.key().decode() for m in take(c, 2)]
c.close()
print("committed events:", seen)  # an inbox drops the 2nd
