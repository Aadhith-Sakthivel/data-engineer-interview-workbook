from confluent_kafka import Producer
from kx import B, new_topic

topic = new_topic("q293-orders")
done = []

def on_delivery(err, msg):             # runs inside poll/flush
    if err:
        done.append(("FAILED", msg.key().decode(), err.name()))
    else:
        done.append((msg.key().decode(), msg.partition(),
                     msg.offset()))

p = Producer({"bootstrap.servers": B, "linger.ms": 50})
for i, key in enumerate(["c42", "c7", "c42", "c19", "c42"]):
    p.produce(topic, key=key, value=f"event-{i}",
              on_delivery=on_delivery)
print("queued, not yet sent:", len(p), "| reports:", len(done))
left = p.flush(10)                     # send + serve callbacks
print("after flush:", left, "queued | reports:", len(done))
for r in sorted(done):
    print(r)
