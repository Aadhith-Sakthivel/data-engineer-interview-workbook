def merge(target, batch, key="id"):
    """Upsert. Raises if the batch has two rows for one key,
    because 'which one wins' would depend on arrival order."""
    keys = [r[key] for r in batch]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        raise ValueError(f"duplicate keys in batch: {dupes}")
    for r in batch:
        target[r[key]] = r
    return target

def latest_per_key(batch, key="id", order="seq"):
    """Highest seq per key; a tie is an error, not a guess."""
    best = {}
    for r in batch:
        b = best.get(r[key])
        if b is not None and r[order] == b[order]:
            raise ValueError(f"tie on {order} for key {r[key]}")
        if b is None or r[order] > b[order]:
            best[r[key]] = r
    return list(best.values())

batch = [{"id": 1, "seq": 7, "tier": "GOLD"},
         {"id": 2, "seq": 3, "tier": "NEW"},
         {"id": 1, "seq": 5, "tier": "SILVER"}]
try:
    merge({}, batch)
except ValueError as e:
    print("ValueError:", e)
t = merge({1: {"id": 1, "seq": 1, "tier": "NEW"}},
          latest_per_key(batch))
print({k: v["tier"] for k, v in sorted(t.items())})
