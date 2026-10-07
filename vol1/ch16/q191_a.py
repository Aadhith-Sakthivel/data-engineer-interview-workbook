import csv
from datetime import date
from decimal import Decimal, InvalidOperation

def parse_fields(raw_id, raw_date, raw_amount):
    if not (raw_id.isascii() and raw_id.isdigit()):
        raise ValueError(f"bad id {raw_id!r}")
    try:
        order_date = date.fromisoformat(raw_date)
    except ValueError:
        raise ValueError(f"bad date {raw_date!r}") from None
    try:
        amount = Decimal(raw_amount)
    except InvalidOperation:
        raise ValueError(f"bad amount {raw_amount!r}") from None
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"bad amount {raw_amount!r}")
    return int(raw_id), order_date, amount

def parse_orders(lines):
    """Parse 'id|YYYY-MM-DD|amount' lines into
    (orders, errors); errors are (line_no, message)."""
    orders, errors = [], []
    for n, fields in enumerate(csv.reader(lines, delimiter="|"),
                               start=1):
        if fields in ([], [""]):
            continue                              # blank line
        if len(fields) != 3:
            errors.append((n, f"{len(fields)} fields, need 3"))
            continue
        try:
            parts = (f.strip() for f in fields)
            orders.append(parse_fields(*parts))
        except ValueError as exc:
            errors.append((n, str(exc)))
    return orders, errors

lines = ["5001|2026-03-01|2400.00", "", "5002|2026-02-30|10",
         "x9|2026-03-02|5", "5003|2026-03-02|-1",
         "5004|2026-03-03", "5005 | 2026-03-04 | 12.5"]
orders, errors = parse_orders(lines)
for o in orders:
    print(o)
for e in errors:
    print(e)
