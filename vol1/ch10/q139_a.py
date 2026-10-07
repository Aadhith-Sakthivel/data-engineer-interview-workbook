from itertools import groupby
from operator import itemgetter

orders = [
    {"id": 5003, "country": "IN", "total": 75.0},
    {"id": 5001, "country": "IN", "total": 2400.0},
    {"id": 5002, "country": "SG", "total": 180.5},
    {"id": 5006, "country": "IN", "total": None},
    {"id": 5005, "country": "GB", "total": 1320.0},
]
print(min(orders, key=lambda o: o["id"])["id"])

def by_country_then_total_desc(o):
    missing = o["total"] is None       # None sorts last
    return (o["country"], missing, -(o["total"] or 0), o["id"])

ranked = sorted(orders, key=by_country_then_total_desc)
print([o["id"] for o in ranked])

country = itemgetter("country")
for key, group in groupby(ranked, key=country):
    print(key, [o["id"] for o in group])

print([k for k, _ in groupby(orders, key=country)])
