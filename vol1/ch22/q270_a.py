MAX_REJECT_RATE = 0.02                 # agreed with consumers

def process(batch):
    """Rows: quarantine bad ones, repair only safe formatting
    (logged, raw value kept), then publish or hold the batch."""
    if not batch:
        return "NO DATA: HOLD, alert owner"
    good, quarantine, repair_log = [], [], []
    for r in batch:
        if r["country"] is None or r["amount"] is None \
                or r["amount"] < 0:      # nulls fail
            quarantine.append((r["id"], "missing or bad value"))
            continue
        fixed = r["country"].strip().upper()
        if fixed != r["country"]:
            repair_log.append((r["id"], r["country"], fixed))
        good.append({**r, "country": fixed,
                     "country_raw": r["country"]})
    rate = len(quarantine) / len(batch)
    head = (f"{len(good)}/{len(batch)} published, "
            f"{len(repair_log)} repaired, {len(quarantine)} "
            f"quarantined ({rate:.1%})")
    if rate > MAX_REJECT_RATE:
        return f"HOLD, alert owner: {len(quarantine)} rejects"
    return head

ok = [{"id": i, "country": " in", "amount": 5.0}
      for i in range(99)] + [{"id": 99, "country": "SG",
                              "amount": None}]
bad = ok[:90] + [{"id": i, "country": None, "amount": 5.0}
                 for i in range(90, 100)]
print(process(ok))
print(process(bad))
print(process([]))
