def parse_broad(row):
    try:
        return float(row["amount"]) * row["qty"]
    except Exception:                     # hides everything
        return 0.0

def parse_specific(row):
    try:
        amount = float(row["amount"])
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"order {row.get('id')}: bad amount "
            f"{row.get('amount')!r}") from exc
    return amount * row["qty"]            # KeyError here = bug

rows = [{"id": 1, "amount": "2.5", "qty": 2},
        {"id": 2, "amount": "n/a", "qty": 1},
        {"id": 3, "amount": "4.0"}]          # qty missing
print([parse_broad(r) for r in rows])
for r in rows:
    try:
        print(parse_specific(r))
    except ValueError as exc:
        print("ValueError:", exc)
    except KeyError as exc:
        print("KeyError:", exc, "(a real bug, not bad data)")
