"""Shared setup for Chapter 26 (confluent-kafka 2.15.1)."""
from confluent_kafka import Consumer, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

B = "localhost:19092"                 # bootstrap servers

def new_topic(name, partitions=3, rf=3):  # create, wait
    admin = AdminClient({"bootstrap.servers": B})
    t = NewTopic(name, partitions, rf)
    for f in admin.create_topics([t]).values():
        f.result()                     # raises on failure
    return name

def consumer(group, topic, **cfg):  # earliest, manual commit
    c = Consumer({"bootstrap.servers": B, "group.id": group,
                  "auto.offset.reset": "earliest",
                  "enable.auto.commit": False, **cfg})
    c.subscribe([topic])
    return c

def take(c, n=1000, idle_s=10):  # stop after idle_s empty polls
    got, idle = [], 0
    while len(got) < n and idle < idle_s:
        ms = c.consume(n - len(got), 1.0)
        for m in ms:
            if m.error():
                raise KafkaException(m.error())
        got, idle = got + ms, (0 if ms else idle + 1)
    return got
