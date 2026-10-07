from datetime import datetime, timedelta

SLO = timedelta(hours=2)        # data at most 2 hours old
WARN = timedelta(hours=1, minutes=30)

def check(now, last_loaded, succeeded):
    age = now - last_loaded
    if age > SLO:
        return f"PAGE: data {age} old (SLO {SLO})"
    if age > WARN:
        return f"warn: data {age} old"
    if not succeeded:
        return "ticket: last run failed, data still fresh"
    return "ok"

now = datetime(2026, 3, 2, 9, 0)
print(check(now, datetime(2026, 3, 2, 8, 10), True))
print(check(now, datetime(2026, 3, 2, 8, 10), False))
print(check(now, datetime(2026, 3, 2, 7, 20), True))
print(check(now, datetime(2026, 3, 2, 6, 30), True))
