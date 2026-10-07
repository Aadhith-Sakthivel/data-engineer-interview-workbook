from datetime import date, timedelta

def missing_dates(present, start, end):
    """Dates in [start, end] (inclusive) absent from present.
    Duplicates and out-of-range dates in present are ignored."""
    if start > end:
        raise ValueError("start after end")
    have = set(present)
    days = (end - start).days + 1
    return [start + timedelta(d) for d in range(days)
            if start + timedelta(d) not in have]

def missing_seq(seen, first, last):
    """Sequence numbers in [first, last] never seen."""
    have = set(seen)
    return [n for n in range(first, last + 1) if n not in have]

loads = [date(2026, 3, 3), date(2026, 3, 1), date(2026, 3, 3),
         date(2026, 3, 6), date(2026, 2, 27)]
gaps = missing_dates(loads, date(2026, 3, 1), date(2026, 3, 6))
print([d.isoformat() for d in gaps])
print(missing_seq([7, 3, 4, 4, 9], 3, 9))
print(missing_dates([], date(2026, 2, 28), date(2026, 3, 1)))
