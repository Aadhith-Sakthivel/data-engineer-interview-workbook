# Daily runs start at 24-hour intervals and usually take 5
# hours; the run for 03-02 takes 30 hours.
hours = {"03-01": 5, "03-02": 30, "03-03": 5, "03-04": 5}

def schedule(max_active_runs):
    ends, starts, peak = [], [], 0
    for i, h in enumerate(hours.values()):
        t = 24 * i                        # scheduled start
        ends = [e for e in ends if e > t]
        if len(ends) >= max_active_runs:  # wait for a slot
            t = min(ends)
            ends.remove(t)
        ends.append(t + h)
        starts.append(t)
        peak = max(peak, sum(e > t for e in ends))
    return starts, peak

for limit in (1, 3):
    starts, peak = schedule(limit)
    print(f"max_active_runs={limit}: starts at hours {starts},"
          f" peak {peak}")
