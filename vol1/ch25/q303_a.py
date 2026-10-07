import time
from confluent_kafka import Consumer, Producer, TopicPartition
from kx import B, new_topic

topic = new_topic("q303-orders", partitions=2)
p = Producer({"bootstrap.servers": B,
              "partitioner": "murmur2_random"})
for i in range(8):                     # 8 events, key c42
    p.produce(topic, key="c42", value=str(i))
p.produce(topic, key="c7", value="x")  # 1 event, key c7
p.flush(10)

c = Consumer({"bootstrap.servers": B, "group.id": "q303",
              "enable.auto.commit": False})
parts = [TopicPartition(topic, 0, 2),  # committed offsets
         TopicPartition(topic, 1, 0)]
c.commit(offsets=parts, asynchronous=False)

for tp in c.committed(parts, timeout=10):
    low, high = c.get_watermark_offsets(tp, timeout=10)
    lag = high - tp.offset
    print(f"p{tp.partition}: committed {tp.offset},",
          f"end {high}, lag {lag}")
c.close()
