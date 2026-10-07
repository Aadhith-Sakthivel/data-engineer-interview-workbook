from collections import Counter

def extract(day):
    """Stand-in for a source query for one business day."""
    data = {"2026-03-01": [("o1", 10), ("o2", 5)],
            "2026-03-02": [("o3", 7)]}
    return [{"day": day, "order": o, "amount": a}
            for o, a in data.get(day, [])]

def load_append(table, day):
    table.extend(extract(day))

def load_overwrite(table, day):
    """Replace exactly one partition: delete, then insert."""
    table[:] = [r for r in table if r["day"] != day]
    table.extend(extract(day))

for load in (load_append, load_overwrite):
    table = []
    for day in ["2026-03-01", "2026-03-02", "2026-03-01"]:
        load(table, day)                  # third call = replay
    per_day = Counter(r["day"] for r in table)
    print(load.__name__, sorted(per_day.items()))

def backfill(table, days, load=load_overwrite):
    for day in days:                      # one partition each
        load(table, day)
    return table

table = backfill([], ["2026-03-01", "2026-03-02"])
again = backfill(list(table), ["2026-03-01", "2026-03-02"])
print("backfill rerun unchanged:", again == table)
