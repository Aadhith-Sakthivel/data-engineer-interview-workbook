def dedupe_latest(events):
    """One event per (source, order_id): the latest ts wins;
    ties go to the higher seq. Output sorted by key."""
    best = {}
    for e in events:
        key = (e["source"], e["order_id"])
        rank = (e["ts"], e["seq"])
        if key not in best or rank > best[key][0]:
            best[key] = (rank, e)
    return [best[k][1] for k in sorted(best)]

events = [
    {"source": "web", "order_id": 1, "ts": "10:00", "seq": 1,
     "status": "NEW"},
    {"source": "web", "order_id": 1, "ts": "10:05", "seq": 2,
     "status": "PAID"},
    {"source": "web", "order_id": 1, "ts": "10:05", "seq": 3,
     "status": "SHIPPED"},
    {"source": "app", "order_id": 1, "ts": "09:00", "seq": 1,
     "status": "NEW"},
    {"source": "web", "order_id": 2, "ts": "11:00", "seq": 1,
     "status": "NEW"},
]
for e in dedupe_latest(events):
    print(e["source"], e["order_id"], e["status"])
print(dedupe_latest([]))
