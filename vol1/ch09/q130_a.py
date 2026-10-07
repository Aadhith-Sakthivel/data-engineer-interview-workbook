from collections import Counter, defaultdict

events = [("C1", "LOGIN"), ("C2", "VIEW"), ("C1", "VIEW"),
          ("C1", "LOGIN"), ("C3", None), ("C2", "VIEW")]

by_type = Counter(t for _, t in events)
print(by_type.most_common())

by_type_known = Counter(t for _, t in events if t is not None)
print(by_type_known["PURCHASE"])           # missing -> 0

per_customer = defaultdict(list)
for cust, t in events:
    per_customer[cust].append(t)
for cust, types in per_customer.items():
    print(cust, types)

counts = {}
for _, t in events:
    counts[t] = counts.get(t, 0) + 1
print(counts == dict(by_type))
