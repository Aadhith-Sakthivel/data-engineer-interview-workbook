from datetime import date

# Governance metadata per dataset (a catalog would hold this)
catalog = {
    "raw.orders": dict(owner="ingest", pii=[],
                       retention_days=400,
                       classification="internal"),
    "raw.customers": dict(owner="crm-data", pii=["email"],
                          retention_days=1095,
                          classification="internal"),
    "tmp.export": dict(owner=None, pii=["email"],
                       retention_days=None,
                       classification=None),
}
REQUIRED = ["owner", "classification", "retention_days"]

for name, m in catalog.items():
    gaps = [f for f in REQUIRED if m.get(f) is None]
    if gaps:
        print(f"{name}: missing {', '.join(gaps)}")
    elif m["pii"] and m["classification"] != "confidential":
        label = m["classification"]
        print(f"{name}: holds PII but is '{label}'")

def past_retention(created, name, today=date(2026, 9, 30)):
    days = catalog[name]["retention_days"]
    return (today - created).days > days

print("raw.customers partition from 2023-01-05 expired:",
      past_retention(date(2023, 1, 5), "raw.customers"))
