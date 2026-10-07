from confluent_kafka import Producer
from kx import B, new_topic

# Replicas on nodes 2 and 3; writes with acks=all need both.
topic = new_topic("q294-pay", assign=[[2, 3]],
                  config={"min.insync.replicas": "2"})

def send(acks, value):
    out = []
    p = Producer({"bootstrap.servers": B, "acks": acks,
                  "message.timeout.ms": 8000})
    def report(err, msg):
        out.append(err.name() if err
                   else f"offset {msg.offset()}")
    p.produce(topic, value=value, on_delivery=report)
    p.flush(15)
    return out[0]

for acks in ["all", "1", "0"]:
    print(f"acks={acks}:", send(acks, f"v-{acks}"))
