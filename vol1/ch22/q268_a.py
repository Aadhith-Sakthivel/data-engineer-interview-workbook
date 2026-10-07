from collections import Counter

# (order_id, day, amount): as extracted, and two loads
source = [(1, "03-01", 10.0), (2, "03-01", 20.0),
          (3, "03-02", 30.0), (4, "03-02", 40.0)]
swapped = [(1, "03-01", 10.0), (2, "03-02", 20.0),
           (3, "03-01", 30.0), (4, "03-02", 40.0)]
doubled = swapped + [(4, "03-02", 40.0)]

def total(rows):
    return len(rows), sum(a for *_, a in rows)

def by_day(rows):
    c = Counter()
    for _, day, a in rows:
        c[day] += a
    return c

def by_key(rows):
    return Counter(k for k, *_ in rows)

print("swapped days, totals match:",
      total(swapped) == total(source))
src_d, tgt_d = by_day(source), by_day(swapped)
for day in sorted(set(src_d) | set(tgt_d)):   # either side
    print(f"  {day}: source {src_d[day]}, target {tgt_d[day]}")
print("duplicate, totals:", total(source), "vs", total(doubled))
extra = by_key(doubled) - by_key(source)
missing = by_key(source) - by_key(doubled)
print("  extra keys:", dict(extra),
      "| missing keys:", dict(missing))
