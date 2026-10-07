from datetime import date, timedelta

WINDOW = 3                           # days a report may change

applied = set()                      # event ids already counted

def process(published, adjustments, event_id, event_day, amount,
            today):
    """Late event: restate its day if it is still inside the
    correction window, else record an adjustment for today."""
    if event_id in applied:
        return "duplicate ignored"
    applied.add(event_id)
    if (today - event_day).days <= WINDOW:
        published[event_day] = (published.get(event_day, 0)
                                + amount)
        return "restated " + event_day.isoformat()
    adjustments.append((today, event_day, amount))
    return "adjustment on " + today.isoformat()

d = date(2026, 3, 1)
published = {d: 100, d + timedelta(1): 80}
adjustments = []
def late(event_id, amount, days_later):
    return process(published, adjustments, event_id, d, amount,
                   d + timedelta(days_later))

print(late("e7", 5, 2))
print(late("e7", 5, 3))                  # redelivered
print(late("e9", 7, 9))
print("published:", {k.isoformat(): v for k, v in
                     sorted(published.items())})
print("adjustments:", [(a.isoformat(), b.isoformat(), x)
                       for a, b, x in adjustments])
