CONTRACT = {"order_id": (int, True), "amount": (float, True),
            "currency": (str, True), "coupon": (str, False)}
CURRENCIES = {"INR", "SGD", "GBP"}

def type_ok(value, typ):
    """Exact types, except that JSON's 12 is a valid float."""
    return type(value) is typ or (typ is float
                                  and type(value) is int)

def validate(rec):
    """Return a list of problems; [] means the record conforms.
    Extra fields are allowed but reported."""
    errs = []
    for field, (typ, required) in CONTRACT.items():
        if rec.get(field) is None:
            if required:
                errs.append(f"missing {field}")
        elif not type_ok(rec[field], typ):
            name = type(rec[field]).__name__
            errs.append(f"{field} is {name}")
    if rec.get("currency") not in CURRENCIES | {None}:
        errs.append(f"unknown currency {rec['currency']!r}")
    extra = sorted(set(rec) - set(CONTRACT))
    if extra:
        errs.append(f"extra fields {extra} (allowed)")
    return errs

records = [
    {"order_id": 1, "amount": 12, "currency": "INR"},
    {"order_id": 2, "amount": "12.5", "currency": "INR"},
    {"order_id": 3, "amount": 9.0, "currency": "USD"},
    {"order_id": 4, "currency": "SGD", "channel": "app"},
]
for r in records:
    print(r["order_id"], validate(r) or "ok")
