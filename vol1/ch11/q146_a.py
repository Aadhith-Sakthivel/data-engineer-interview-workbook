totals = [2400.0, 180.5, 75.0, 560.0]

big = [t for t in totals if t > 100]      # evaluated now
lazy = (t for t in totals if t > 100)     # evaluated on demand

totals.append(999.0)                      # change the source
print(big)
print(list(lazy))                         # sees the new value

print(sum(t for t in totals if t > 100))  # no temporary list
print(sum(t for t in totals if t > 5000)) # empty -> 0
