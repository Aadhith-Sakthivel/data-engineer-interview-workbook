import time
from collections import deque
from confluent_kafka import Consumer, Producer
from kx import B, new_topic

topic = new_topic("q302-orders", partitions=1)
p = Producer({"bootstrap.servers": B})
for i in range(20):
    p.produce(topic, value=str(i))
p.flush(10)

c = Consumer({"bootstrap.servers": B, "group.id": "q302",
              "auto.offset.reset": "earliest",
              "enable.auto.commit": False})
c.subscribe([topic])
buffer, CAP = deque(), 6               # bounded work queue
done, peak, paused, while_paused = [], 0, False, 0
deadline = time.time() + 60
while len(done) < 20 and time.time() < deadline:
    batch = [m for m in c.consume(5, 0.5) if not m.error()]
    if paused:
        while_paused += len(batch)
    buffer.extend(int(m.value()) for m in batch)
    peak = max(peak, len(buffer))
    if len(buffer) >= CAP and not paused:
        c.pause(c.assignment())  # 1 partition, no rebalance
        paused = True
    for _ in range(2):                 # slow worker: 2 per loop
        if buffer:
            done.append(buffer.popleft())
    if paused and len(buffer) <= 2:
        c.resume(c.assignment()); paused = False
c.close()
print("processed in order:", done == list(range(20)))
print("peak buffer <= CAP - 1 + batch:", peak <= CAP - 1 + 5)
print("records returned while paused:", while_paused)
