orders = [
    {"id": 5001, "status": "DELIVERED", "total": 2400.0},
    {"id": 5002, "status": "SHIPPED",   "total": 180.5},
    {"id": 5004, "status": "CANCELLED", "total": 560.0},
    {"id": 5005, "status": "DELIVERED", "total": 1320.0},
]
live = [o["id"] for o in orders if o["status"] != "CANCELLED"]
statuses = {o["status"] for o in orders}
total_by_id = {o["id"]: o["total"] for o in orders}
print(live)
print(sorted(statuses))
print(total_by_id[5002])

# Duplicate keys in a dict comprehension: the last one wins.
id_by_status = {o["status"]: o["id"] for o in orders}
print(id_by_status["DELIVERED"])
