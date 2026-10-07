import csv
from datetime import datetime
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation

def run(lines):
    """lines: 'order_id|country|updated_at|amount'.
    Validate -> keep latest per order -> totals by country.
    Returns (totals, report); nothing is silently dropped."""
    report = Counter()
    errors, latest = [], {}
    for n, f in enumerate(csv.reader(lines, delimiter="|"), 1):
        if f in ([], [""]):
            continue
        report["read"] += 1
        try:
            if len(f) != 4:
                raise ValueError(f"{len(f)} fields")
            oid, country, ts, raw = (x.strip() for x in f)
            if not (oid.isascii() and oid.isdigit()):
                raise ValueError(f"bad id {oid!r}")
            try:
                when = datetime.fromisoformat(ts)
            except ValueError:
                raise ValueError(f"bad time {ts!r}") from None
            try:
                amount = Decimal(raw)
            except InvalidOperation:
                raise ValueError(f"bad amount {raw!r}") \
                    from None
        except ValueError as exc:
            errors.append((n, str(exc)))
            report["rejected"] += 1
            continue
        key, rank = int(oid), (when, n)   # later line wins ties
        if key in latest:
            report["superseded"] += 1
        if key not in latest or rank > latest[key][0]:
            latest[key] = (rank, (country.upper() or "UNKNOWN",
                                  amount))
    totals = defaultdict(Decimal)
    for _, (country, amount) in latest.values():
        totals[country] += amount
    report["kept"] = len(latest)
    assert report["read"] == (report["rejected"]
                              + report["superseded"]
                              + report["kept"])
    return dict(sorted(totals.items())), dict(report), errors

lines = ["1|in|2026-03-01|10.00", "2|SG|2026-03-01|5.50",
         "1|IN|2026-03-02|12.00", "3||2026-03-01|1.25",
         "x|IN|2026-03-01|9", "4|GB|2026-03-01|abc",
         "2|SG|2026-03-01|6.00", "5|GB|2026-03-01"]
totals, report, errors = run(lines)
for country, total in totals.items():
    print(country, total)
print(report)
for e in errors:
    print(e)
