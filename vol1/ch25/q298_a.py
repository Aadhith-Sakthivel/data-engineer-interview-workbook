import json
from decimal import Decimal
from confluent_kafka import Producer, KafkaException
from kx import B, new_topic

topic = new_topic("q298-orders", partitions=1)

def serialize(event):
    """Explicit, versioned JSON; money as a string."""
    body = {"v": 1, "order_id": event["order_id"],
            "status": event["status"],
            "amount": str(event["amount"])}
    return json.dumps(body, separators=(",", ":")).encode()

event = {"order_id": 5001, "status": "PAID",
         "amount": Decimal("2400.00")}
print(serialize(event))

try:                          # no silent float rounding
    json.dumps({"amount": Decimal("1.10")})
except TypeError as e:
    print("Decimal without a rule:", type(e).__name__)

p = Producer({"bootstrap.servers": B})
try:                                   # 2 MB payload
    p.produce(topic, value=b"x" * 2_000_000)
except KafkaException as e:
    print("2 MB value:", e.args[0].name())
