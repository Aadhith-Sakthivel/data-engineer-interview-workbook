def required(field):
    def rule(row):
        if row.get(field) in (None, ""):
            return f"{field} is required"
    return rule

def one_of(field, allowed):
    def rule(row):
        value = row.get(field)
        if value not in (None, "") and value not in allowed:
            return f"{field}={value!r} not allowed"
    return rule

def validate(rows, rules):
    """Split rows into (valid, rejects). Every rule runs,
    so a reject lists all of its problems."""
    valid, rejects = [], []
    for row in rows:
        problems = [p for rule in rules if (p := rule(row))]
        if problems:
            rejects.append((row.get("id"), problems))
        else:
            valid.append(row)
    return valid, rejects

def pipeline(*steps):
    def run(row):
        for step in steps:
            row = step(row)
        return row
    return run

def clean_status(row):
    status = (row.get("status") or "").strip().upper()
    return {**row, "status": status}         # new dict

def add_net(row):
    net = row["total"] - (row.get("discount") or 0)
    return {**row, "net": net}

RULES = [required("status"), required("total"),
         one_of("status", {"NEW", "SHIPPED", "DELIVERED"})]

def load(rows):
    cleaned = [clean_status(r) for r in rows]
    valid, rejects = validate(cleaned, RULES)
    return [pipeline(add_net)(r) for r in valid], rejects

rows = [
    {"id": 1, "status": " shipped ", "total": 100.0,
     "discount": 5.0},
    {"id": 2, "status": "LOST", "total": 50.0},
    {"id": 3, "status": "", "total": None},
    {"id": 4, "status": "new", "total": 20.0},
]
loaded, rejects = load(rows)
for r in loaded:
    print(r["id"], r["status"], r["net"])
for reject in rejects:
    print("reject", reject)
print(repr(rows[0]["status"]))              # input unchanged
