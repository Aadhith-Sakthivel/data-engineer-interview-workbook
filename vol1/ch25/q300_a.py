from confluent_kafka import Consumer, Producer
from kx import B, new_topic

topic = new_topic("q300-orders", partitions=1)
p = Producer({"bootstrap.servers": B})
for i in range(6):
    p.produce(topic, value=f"e{i}")
p.flush(10)

def consumer(group):
    c = Consumer({"bootstrap.servers": B, "group.id": group,
                  "enable.auto.commit": False,
                  "auto.offset.reset": "earliest"})
    c.subscribe([topic])
    return c

def take(c, n):                        # exactly n records
    out = []
    while len(out) < n:
        out += [m for m in c.consume(n - len(out), 1.0)
                if not m.error()]
    return out

# At least once: process, then commit. Crash after e3, e4.
done = []
c = consumer("g-at-least-once")
batch = take(c, 3)
done += [m.value().decode() for m in batch]
c.commit(message=batch[-1], asynchronous=False)
done += [m.value().decode() for m in take(c, 2)]
c.close()                      # crash: no further commit
c = consumer("g-at-least-once")
done += [m.value().decode() for m in take(c, 3)]
c.close()
print("at least once processed:", " ".join(done))

# At most once: commit, then process. Crash before processing.
done = []
c = consumer("g-at-most-once")
batch = take(c, 3)
c.commit(message=batch[-1], asynchronous=False)
c.close()                              # crash before processing
c = consumer("g-at-most-once")
done += [m.value().decode() for m in take(c, 3)]
c.close()
print("at most once processed: ", " ".join(done))
