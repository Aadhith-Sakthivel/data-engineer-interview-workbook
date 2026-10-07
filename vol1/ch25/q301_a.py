import time
from confluent_kafka import Consumer, KafkaError, KafkaException
from kx import B, new_topic

topic = new_topic("q301-orders")       # 3 partitions
log = []

def member(name):
    c = Consumer({"bootstrap.servers": B, "group.id": "q301",
                  "enable.auto.commit": False})
    def on_assign(cons, parts):
        log.append((name, "assigned", len(parts)))
    def on_revoke(cons, parts):
        log.append((name, "revoked", len(parts)))
        try:                           # last chance to commit
            cons.commit(asynchronous=False)
        except KafkaException as e:  # allow only "no offset"
            if e.args[0].code() != KafkaError._NO_OFFSET:
                raise
    c.subscribe([topic], on_assign=on_assign,
                on_revoke=on_revoke)
    return c

def owned():                           # sorted counts A, B
    own = {"A": 0, "B": 0}
    for name, event, n in log:
        own[name] = n if event == "assigned" else own[name] - n
    return sorted(own.values())

a = member("A")
deadline = time.time() + 15
while not log and time.time() < deadline:
    a.poll(0.5)
b = member("B")                        # B joins: rebalance
deadline = time.time() + 30
while (owned()[0] == 0 or sum(owned()) < 3) \
        and time.time() < deadline:
    a.poll(0.2); b.poll(0.2)
for name in "AB":
    print(name, [(e, n) if e == "revoked" else e
                 for m, e, n in log if m == name])
print("partitions now:", owned())
a.close(); b.close()
