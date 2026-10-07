from collections import defaultdict
from decimal import Decimal

def totals_by_country(rows):
    """Sum amounts per country. Missing country -> 'UNKNOWN';
    missing amount -> counted separately, not as zero."""
    totals = defaultdict(Decimal)
    counts = defaultdict(int)
    missing_amount = 0
    for r in rows:
        country = (r.get("country") or "").strip().upper()
        country = country or "UNKNOWN"
        amount = r.get("amount")
        if amount is None:
            missing_amount += 1
            continue
        totals[country] += Decimal(str(amount))
        counts[country] += 1
    report = {c: (counts[c], totals[c]) for c in sorted(totals)}
    return report, missing_amount

rows = [{"country": "IN", "amount": 10.1},
        {"country": "in ", "amount": 20.2},
        {"country": None, "amount": 5},
        {"country": "SG", "amount": None},
        {"amount": 1.05}]
report, missing = totals_by_country(rows)
for country, (n, total) in report.items():
    print(country, n, total)
print("missing amount:", missing)
print(sum([10.1, 20.2]), Decimal("10.1") + Decimal("20.2"))
