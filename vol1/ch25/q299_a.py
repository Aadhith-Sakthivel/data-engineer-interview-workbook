import time
from confluent_kafka import Consumer, Producer
from kx import B, new_topic

topic = new_topic("q299-orders", partitions=1)
p = Producer({"bootstrap.servers": B})
for i in range(3):
    p.produce(topic, key="c42", value=f"event-{i}")
p.flush(10)

c = Consumer({"bootstrap.servers": B, "group.id": "q299",
              "auto.offset.reset": "earliest",
              "session.timeout.ms": 6000,
              "max.poll.interval.ms": 6000})
c.subscribe([topic])
seen = []
try:
    while len(seen) < 3:
        msg = c.poll(1.0)              # None = nothing yet
        if msg is None:
            continue
        if msg.error():          # errors arrive as messages
            print("error:", msg.error().name())
            continue
        seen.append((msg.offset(), msg.value().decode()))
    print("read:", seen)
    time.sleep(10)                     # "slow processing"
    msg = c.poll(5.0)
    print("after 10 s without poll:",
          msg.error().name() if msg and msg.error() else msg)
finally:
    c.close()                          # leave the group cleanly
