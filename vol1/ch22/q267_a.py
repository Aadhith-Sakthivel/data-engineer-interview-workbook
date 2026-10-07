from datetime import datetime as dt

EXPECTED = ["IN", "SG", "GB"]           # partitions per day
SLA = dt(2026, 3, 2, 6, 0)              # on time: at or before
# country -> (arrived at, rows); GB is late, SG is thin
arrivals = {"IN": (dt(2026, 3, 2, 4, 10), 1840),
            "SG": (dt(2026, 3, 2, 6, 0), 31),
            "GB": (dt(2026, 3, 2, 7, 45), 455)}
MIN_ROWS = {"IN": 1500, "SG": 400, "GB": 300}   # from history

def check(now):
    out = []
    for c in EXPECTED:
        at, rows = arrivals[c]
        if at > now:
            state = "MISSING" + (" (SLA breached)" if now > SLA
                                 else "")
        elif rows < MIN_ROWS[c]:
            state = f"INCOMPLETE ({rows} < {MIN_ROWS[c]} rows)"
        else:
            state = "ok" + (" (late)" if at > SLA else "")
        out.append(f"{c}: {state}")
    return out

for now in (dt(2026, 3, 2, 6, 1), dt(2026, 3, 2, 9, 0)):
    print(f"at {now:%H:%M}:")
    for line in check(now):
        print("  " + line)
