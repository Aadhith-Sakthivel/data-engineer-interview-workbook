from confluent_kafka import Producer
from kx import B

topic = "q294-pay"                     # node 3 is now stopped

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

for acks in ["all", "1"]:
    print(f"acks={acks}:", send(acks, f"w-{acks}"))
