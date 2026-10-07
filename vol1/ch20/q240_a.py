def append(target, batch):
    target.extend(batch)

def append_once(target, ledger, batch_id, batch):
    """Skip a batch whose id is already recorded. In a real
    system, the rows and the ledger entry commit together."""
    if batch_id in ledger:
        return "skipped"
    target.extend(batch)
    ledger.add(batch_id)
    return "loaded"

batch = [{"event_id": "e1", "amt": 5},
         {"event_id": "e2", "amt": 7}]
plain = []
append(plain, batch); append(plain, batch)       # retry
print("plain append after retry:", len(plain), "rows")

guarded, ledger = [], set()
for attempt in (1, 2):
    print("attempt", attempt, append_once(guarded, ledger,
                                           "orders/2026-03-01",
                                           batch))
print("guarded append:", len(guarded), "rows")

# duplicates can also come from the source itself:
events = batch + [{"event_id": "e2", "amt": 7}]
seen = {e["event_id"]: e for e in events}   # dedupe by key
print("source rows:", len(events),
      "| distinct events:", len(seen))
