import time
from confluent_kafka import Producer, KafkaException

# No broker listens on this port: every attempt fails.
p = Producer({"bootstrap.servers": "localhost:1",
              "retries": 1000000,      # "retry forever"?
              "message.timeout.ms": 3000,
              "log_level": 0})
result = []
start = time.monotonic()
p.produce("any-topic", value="x",
          on_delivery=lambda e, m: result.append(e.name()))
p.flush(10)
took = time.monotonic() - start
print("delivery report:", result[0])
print("gave up within 2-6 s:", 2 < took < 6)

# Idempotence caps in-flight requests to keep order.
try:
    Producer({"bootstrap.servers": "localhost:1",
              "enable.idempotence": True,
              "max.in.flight.requests.per.connection": 10})
except KafkaException as e:
    print("in-flight 10 + idempotence:", e.args[0].name())
