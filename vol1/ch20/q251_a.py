import hashlib

def fingerprint(rows):
    """Row count plus an order-independent checksum: the sum of
    per-row hashes, so row order doesn't matter."""
    total = 0
    for r in rows:
        h = hashlib.sha256(repr(sorted(r.items())).encode())
        total = (total + int(h.hexdigest()[:16], 16)) % 2**64
    return len(rows), total

source = [{"id": 1, "amt": "10.00"}, {"id": 2, "amt": "5.00"}]
good   = [source[1], source[0]]                 # reordered only
bad    = [{"id": 1, "amt": "10.00"}, {"id": 2, "amt": "5.01"}]

print("counts match (bad load):", len(bad) == len(source))
print("fingerprint matches, good:",
      fingerprint(good) == fingerprint(source))
print("fingerprint matches, bad: ",
      fingerprint(bad) == fingerprint(source))

# False positive: the source changed after the extract ran
loaded = list(source)                  # what the load wrote
source_now = source + [{"id": 3, "amt": "1.00"}]
print("vs live source:", fingerprint(loaded)
      == fingerprint(source_now),
      "| vs extract snapshot:",
      fingerprint(loaded) == fingerprint(source))
