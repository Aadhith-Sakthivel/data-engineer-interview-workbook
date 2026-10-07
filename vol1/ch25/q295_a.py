from confluent_kafka import Producer, KafkaException
from kx import B, new_topic

topic = new_topic("q295-orders", partitions=1)

# 1. Idempotence forces acks=all; a conflicting setting fails.
try:
    Producer({"bootstrap.servers": B,
              "enable.idempotence": True, "acks": 1})
except KafkaException as e:
    err = e.args[0]
    print("acks=1 + idempotence:", err.name())
    print(" ", err.str()[:58])

# 2. It cannot stop the application sending twice.
p = Producer({"bootstrap.servers": B,
              "enable.idempotence": True})
offsets = []
for attempt in (1, 2):                 # app-level resend
    p.produce(topic, key="o-5001", value="paid",
              on_delivery=lambda e, m:
              offsets.append(e.name() if e else m.offset()))
    p.flush(10)
print("same event sent twice -> offsets", offsets)
