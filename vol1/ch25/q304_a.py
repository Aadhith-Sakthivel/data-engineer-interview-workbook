import json
from confluent_kafka import (Consumer, KafkaException,
                             Producer, TopicPartition)
from kx import B, new_topic

topic = new_topic("q304-orders")       # 3 partitions
p = Producer({"bootstrap.servers": B,
              "enable.idempotence": True,
              "partitioner": "murmur2_random"})
for seq, status in enumerate(["PLACED", "PAID", "SHIPPED"], 1):
    for o in ["o1", "o2", "o3", "o4"]:
        ev = {"id": f"{o}-{seq}", "order": o, "seq": seq,
              "status": status}
        p.produce(topic, key=o, value=json.dumps(ev))
p.flush(10)

sink, processed = {}, []               # sink: order -> latest

def apply(ev):                         # idempotent upsert
    cur = sink.get(ev["order"])
    if cur is None or ev["seq"] > cur["seq"]:
        sink[ev["order"]] = ev

def run(limit, commit_every=4):
    c = Consumer({"bootstrap.servers": B, "group.id": "q304",
                  "auto.offset.reset": "earliest",
                  "enable.auto.commit": False})
    c.subscribe([topic])
    n, idle = 0, 0
    while n < limit and idle < 10:
        m = c.poll(1.0)
        if m is None:
            idle += 1; continue
        if m.error():
            raise KafkaException(m.error())
        ev = json.loads(m.value()); apply(ev)
        processed.append(ev["id"]); n += 1
        if n % commit_every == 0:
            c.commit(asynchronous=False)   # after processing
    c.close()                          # crash: no final commit

run(limit=6)                  # crash after 6, commit at 4
run(limit=100)                # restart, read to the end
dups = len(processed) - len(set(processed))
print("records processed:", len(processed),
      "| duplicates:", dups)
print("sink:", " ".join(f"{o}={e['status']}"
                       for o, e in sorted(sink.items())))
c = Consumer({"bootstrap.servers": B, "group.id": "q304"})
parts = [TopicPartition(topic, n) for n in range(3)]
done = sum(tp.offset for tp in c.committed(parts, timeout=10))
print("committed offsets total:", done, "of 12")
c.close()
