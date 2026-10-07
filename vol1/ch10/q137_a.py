totals = ["2400.00", "180.50", "", "75.00"]

parsed = map(float, filter(None, totals))    # lazy iterator
print(type(parsed).__name__)
print(list(parsed))
print(list(parsed))                           # already consumed

values = [float(t) for t in totals if t]      # a list, reusable
print(values, sum(values))

big = (float(t) for t in totals if t)         # lazy again
print(max(big))
