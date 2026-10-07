from confluent_kafka import Producer, TopicPartition
from kx import B, consumer, new_topic, take

src = new_topic("q307-orders", partitions=1)
out = new_topic("q307-totals", partitions=1)
p = Producer({"bootstrap.servers": B})
for amount in [10, 20, 30, 40]:
    p.produce(src, value=str(amount))
p.flush(10)

c = consumer("q307", src,
             **{"isolation.level": "read_committed"})
tp = Producer({"bootstrap.servers": B,
               "transactional.id": "q307-app"})
tp.init_transactions()                 # fences older instances

batch = take(c, 4)
tp.begin_transaction()
for m in batch:                        # transform: add 10 % tax
    tp.produce(out, value=str(int(m.value()) * 11 // 10))
tp.send_offsets_to_transaction(       # input offsets, same txn
    c.position(c.assignment()), c.consumer_group_metadata())
tp.commit_transaction()          # outputs + offsets, or none

done = c.committed([TopicPartition(src, 0)], timeout=10)
print("committed input offset:", done[0].offset)
r = consumer("q307-check", out)  # default: read_committed
vals = [m.value().decode() for m in take(r, 4)]
print("output (read_committed):", vals)
c.close(); r.close()
