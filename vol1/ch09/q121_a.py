# A record with a fixed shape: a tuple.
order = (5001, 101, "DELIVERED")
order_id, customer_id, status = order

# A collection that grows: a list.
batch = []
batch.append(order)
batch.append((5002, 102, "SHIPPED"))
print(order_id, status, len(batch))

try:
    order[2] = "CANCELLED"
except TypeError as exc:
    print("TypeError:", exc)

# Immutability is shallow: the tuple can't change,
# but a list inside it can.
tagged = (5003, ["priority"])
tagged[1].append("gift")
print(tagged)
