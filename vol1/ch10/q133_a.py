def net_total(total, discount=None):
    """Return total minus discount; a missing discount is 0."""
    return total - (discount or 0)

def load_batch(rows, *, dry_run=False):
    """Keyword-only flag: callers must name it."""
    return 0 if dry_run else len(rows)

print(net_total(2400.0, 200.0), net_total(180.5))
rows = [1, 2, 3]
print(load_batch(rows), load_batch(rows, dry_run=True))
try:
    load_batch(rows, True)
except TypeError as exc:
    print("TypeError:")
    print(" ", exc)

totals = [3.0, 1.0, 2.0]
result = totals.sort()          # sorts in place, returns None
print(result, totals)
print(sorted([3.0, 1.0, 2.0]))  # returns a new list
