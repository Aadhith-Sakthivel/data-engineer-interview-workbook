CONTRACT = {"order_id": ("int", False),     # (type, nullable)
            "amount": ("decimal", False),
            "country": ("str", True)}

def check(contract, proposed):
    """Classify a producer's proposed schema against the
    contract. Returns (compatible, reasons)."""
    reasons = []
    for col, (typ, nullable) in contract.items():
        if col not in proposed:
            reasons.append(f"removes {col}")
        elif proposed[col][0] != typ:
            reasons.append(f"changes {col} type to "
                           f"{proposed[col][0]}")
        elif nullable is False and proposed[col][1]:
            reasons.append(f"makes {col} nullable")
    for col, (typ, nullable) in proposed.items():
        if col not in contract and not nullable:
            reasons.append(f"adds required {col}, no default")
    return (not reasons), reasons

C = CONTRACT
changes = {
    "add optional column": {**C, "channel": ("str", True)},
    "add required column": {**C, "channel": ("str", False)},
    "rename country": {"order_id": ("int", False),
                       "amount": ("decimal", False),
                       "country_code": ("str", True)},
    "amount to float": {**C, "amount": ("float", False)},
    "amount nullable": {**C, "amount": ("decimal", True)},
}
for name, proposed in changes.items():
    ok, why = check(CONTRACT, proposed)
    print(f"{name:20} {'ok' if ok else 'BREAKING:'}",
          "; ".join(why))
