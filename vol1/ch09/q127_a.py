def dig(record, *path, default=None):
    """Follow keys/indexes; return default if any step
    is missing or None."""
    current = record
    for step in path:
        if current is None:
            return default
        try:
            current = current[step]
        except (KeyError, IndexError, TypeError):
            return default
    return default if current is None else current

events = [
    {"order_id": 5001,
     "customer": {"id": 101, "address": {"country": "IN"}},
     "items": [{"sku": "P1", "qty": 2},
               {"sku": "P2", "qty": 1}]},
    {"order_id": 5002, "customer": None, "items": []},
    {"order_id": 5003,
     "customer": {"id": 104}, "items": [{"sku": "P3"}]},
]
for e in events:
    print(e["order_id"], dig(e, "customer", "address",
                             "country", default="UNKNOWN"))

# One output row per item: the grain changes.
rows = [
    (e["order_id"], item["sku"], item.get("qty", 0))
    for e in events
    for item in e.get("items") or []
]
print(rows)
