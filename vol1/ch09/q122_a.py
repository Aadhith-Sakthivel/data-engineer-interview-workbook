ids = ["C3", "C1", "C3", "C2", "C1"]

unique = set(ids)
print(len(unique))
print(sorted(unique))            # a deterministic order

first_seen = list(dict.fromkeys(ids))
print(first_seen)                # first-seen order kept

rows = [{"id": "C1"}, {"id": "C1"}]
try:
    set(rows)
except TypeError as exc:
    print("TypeError:", exc)
print(len({r["id"] for r in rows}))
