# (minute, dataset, rule, severity); the mart alerts first
raw = [(4, "mart.revenue", "freshness", "page"),
       (5, "orders", "freshness", "page"),
       (10, "orders", "freshness", "page"),
       (12, "orders", "row_count", "warn"),
       (15, "orders", "freshness", "page"),
       (21, "mart.revenue", "row_count", "warn"),
       (40, "fx_rates", "null_rate", "ticket")]
UPSTREAM = {"mart.revenue": "orders"}        # from lineage
OWNER = {"orders": "ingest team", "fx_rates": "ingest team",
         "mart.revenue": "analytics team"}
WINDOW = 60                                  # minutes
RANK = ["page", "warn", "ticket"]

def root(ds, alerting):
    """Walk up lineage while the upstream is also alerting."""
    while UPSTREAM.get(ds) in alerting:
        ds = UPSTREAM[ds]
    return ds

alerting = {ds for _, ds, _, _ in raw}
incidents = []
for minute, ds, rule, sev in raw:
    r = root(ds, alerting)
    open_inc = [i for i in incidents if i["root"] == r
                and minute - i["start"] <= WINDOW]
    if open_inc:
        open_inc[0]["alerts"].append((ds, sev))
    else:                     # new root, or window expired
        incidents.append({"root": r, "start": minute,
                          "alerts": [(ds, sev)]})

for inc in incidents:
    r, alerts = inc["root"], inc["alerts"]
    sev = min((s for _, s in alerts), key=RANK.index)
    others = sorted({OWNER[d] for d, _ in alerts} - {OWNER[r]})
    print(f"{r}: {len(alerts)} alert(s) -> 1 {sev} "
          f"to {OWNER[r]}")
    if others:
        print("   notify, no page:", ", ".join(others))
