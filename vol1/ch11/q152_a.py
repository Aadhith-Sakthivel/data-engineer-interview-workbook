import json, os, tempfile, tracemalloc
from collections import defaultdict

path = os.path.join(tempfile.mkdtemp(), "orders.jsonl")
with open(path, "w", encoding="utf-8") as f:
    for n in range(200_000):                 # synthetic input
        country = ("IN", "SG", "GB", "AE")[n % 4]
        amount = "oops" if n % 50_000 == 7 else (n % 500) / 2
        f.write(json.dumps({"id": n, "country": country,
                            "amount": amount}) + "\n")

def summarize(path):
    totals = defaultdict(float)              # grows by country,
    counts = defaultdict(int)                # not by row
    bad = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            amount = rec.get("amount")
            if not isinstance(amount, (int, float)):
                bad += 1
                continue
            totals[rec["country"]] += amount
            counts[rec["country"]] += 1
    return dict(sorted(totals.items())), dict(counts), bad

tracemalloc.start()
totals, counts, bad = summarize(path)
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()

for country, total in totals.items():
    print(country, total)
print(sum(counts.values()), bad)
print(f"file: {os.path.getsize(path) / 1e6:.1f} MB, "
      f"peak traced: under 1 MB: {peak < 1_000_000}")
