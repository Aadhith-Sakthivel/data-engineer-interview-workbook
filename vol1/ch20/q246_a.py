# Transport delivers at least once: message m2 arrives twice
# (redelivered after a lost acknowledgment).
delivered = [("m1", 101, 50), ("m2", 102, 70), ("m2", 102, 70),
             ("m3", 101, 20)]

balance_add, balance_set, emails = {}, {}, []
for msg_id, cust, amount in delivered:
    balance_add[cust] = balance_add.get(cust, 0) + amount
    balance_set[(cust, msg_id)] = amount       # keyed upsert
    emails.append(msg_id)                      # side effect

totals = {}
for (cust, _), amount in balance_set.items():
    totals[cust] = totals.get(cust, 0) + amount
print("additive sink:  ", dict(sorted(balance_add.items())))
print("idempotent sink:", dict(sorted(totals.items())))
distinct = len({m for m, *_ in delivered})
print("emails sent:", len(emails), "for", distinct, "messages")
