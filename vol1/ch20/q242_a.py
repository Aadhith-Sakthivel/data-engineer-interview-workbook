# A consistent snapshot taken at log position (LSN) 100, then
# change events. The consumer receives them out of order.
snapshot = {"lsn": 100, "rows": {1: "NEW", 2: "NEW"}}
changes = [
    {"lsn": 103, "op": "u", "id": 1, "status": "SHIPPED"},
    {"lsn": 101, "op": "u", "id": 1, "status": "PAID"},
    {"lsn": 102, "op": "d", "id": 2},
    {"lsn": 104, "op": "i", "id": 3, "status": "NEW"},
    {"lsn": 99,  "op": "u", "id": 2, "status": "NEW"},  # old
]

def apply(rows, events):
    rows = dict(rows)
    for e in events:
        if e["op"] == "d":
            rows.pop(e["id"], None)
        else:
            rows[e["id"]] = e["status"]
    return rows

naive = apply(snapshot["rows"], changes)       # arrival order
after = [e for e in changes if e["lsn"] > snapshot["lsn"]]
right = apply(snapshot["rows"],
              sorted(after, key=lambda e: e["lsn"]))
print("arrival order:", naive)
print("by LSN, after snapshot:", right)
