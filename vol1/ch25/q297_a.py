from collections import Counter
from confluent_kafka import Producer
from kx import B, new_topic

topic = new_topic("q297-orders")

def partitions(cfg, keys):
    got = {}
    p = Producer({"bootstrap.servers": B, **cfg})
    for k in keys:
        p.produce(topic, key=k, value="x", on_delivery=lambda
                  e, m: got.setdefault(m.key().decode(),
                                       e or m.partition()))
    p.flush(10)
    return [got[k] for k in keys]

keys = ["c42", "c7", "c19"]
print("librdkafka default:", partitions({}, keys))
print("murmur2_random:    ",
      partitions({"partitioner": "murmur2_random"}, keys))

# A hot key: 90 of 100 events belong to one customer.
events = ["c42"] * 90 + [f"c{i}" for i in range(100, 110)]
spread = Counter(partitions({}, events))
print("records per partition:", sorted(spread.items()))
