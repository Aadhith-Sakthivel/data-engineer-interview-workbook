import re

ORDER_REF = re.compile(r"ORD-([A-Z]{2})-([0-9]{4})-([0-9]{6})")

def parse_order_ref(ref):
    m = ORDER_REF.fullmatch(ref.strip())
    if m is None:
        raise ValueError(f"bad order ref: {ref!a}")
    country, year, seq = m.groups()
    return country, int(year), seq      # seq stays text

refs = ["ORD-IN-2026-000123", " ORD-SG-2026-004500 ",
        "ORD-IN-26-1", "ORD-IN-2026-000123-X",
        "ORD-IN-2026-000\u0661\u0662\u0663"]
for ref in refs:
    try:
        print(parse_order_ref(ref))
    except ValueError as exc:
        print("reject:", exc)
