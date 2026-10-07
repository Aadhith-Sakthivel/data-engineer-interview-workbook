from confluent_kafka import KafkaException, Producer
from kx import B, consumer, new_topic, take

out = new_topic("q308-out", partitions=1)

def txp():
    p = Producer({"bootstrap.servers": B,
                  "transactional.id": "q308-app"})
    p.init_transactions()
    return p

a = txp()                              # instance 1
a.begin_transaction(); a.produce(out, value="committed")
a.commit_transaction()
a.begin_transaction(); a.produce(out, value="aborted")
a.flush(10); a.abort_transaction()     # sent, then aborted
a.begin_transaction(); a.produce(out, value="zombie")
a.flush(10)                            # sent, not committed

b = txp()                              # instance 2, same id
try:
    a.commit_transaction()             # the old instance tries
except KafkaException as e:
    err = e.args[0]
    print("old instance:", err.name(), "| fatal:", err.fatal())
b.begin_transaction(); b.produce(out, value="from-new")
b.commit_transaction()

def read(level):
    c = consumer(level, out, **{"isolation.level": level})
    got = [m.value().decode() for m in take(c)]
    c.close()
    return got

print("read_committed:  ", read("read_committed"))
print("read_uncommitted:", read("read_uncommitted"))
