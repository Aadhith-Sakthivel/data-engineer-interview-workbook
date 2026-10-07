WINDOW = "the day's partition, after load, before publish"
RULES = [
    {"name": "amount present", "grain": "order",
     "window": WINDOW,
     "nulls": "count as failures",
     "applies": lambda r: True,
     "test": lambda r: r["amount"] is not None,
     "max_fail_rate": 0.01, "severity": "block",
     "action": "hold publish; page loader owner"},
    {"name": "amount >= 0", "grain": "order", "window": WINDOW,
     "nulls": "skipped (the rule above counts them)",
     "applies": lambda r: r["amount"] is not None,
     "test": lambda r: r["amount"] >= 0,
     "max_fail_rate": 0.0, "severity": "warn",
     "action": "quarantine rows; ticket to source team"},
]

def evaluate(rule, rows):
    rows = [r for r in rows if rule["applies"](r)]
    if not rows:                  # empty input is not a pass
        return "NO DATA -> " + rule["severity"].upper()
    failed = sum(not rule["test"](r) for r in rows)
    rate = failed / len(rows)
    ok = rate <= rule["max_fail_rate"]    # boundary passes
    return (f"{failed}/{len(rows)} failed ({rate:.1%}) -> "
            + ("PASS" if ok else rule["severity"].upper()))

batch = [{"amount": a} for a in [5, 7, None, -2, 3, 4, 6, 8]]
for rule in RULES:
    print(f"{rule['name']:15}", evaluate(rule, batch))
at_limit = [{"amount": None}] + [{"amount": 1}] * 99
print("1 in 100 missing:", evaluate(RULES[0], at_limit))
print("empty partition: ", evaluate(RULES[0], []))
