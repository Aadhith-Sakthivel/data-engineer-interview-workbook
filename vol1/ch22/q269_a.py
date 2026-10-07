# Three weeks of daily orders: about 1,000 on weekdays and
# 400 at weekends, with one genuine drop on the last Friday.
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
noise = [0, 20, -15, 10, -25, 12, -8]
series = [(f"w{w}{d}", (400 if d in ("Sat", "Sun") else 1000)
           + noise[(w * 3 + i) % 7])
          for w in range(1, 4) for i, d in enumerate(days)]
series[18] = ("w3Fri", 610)

def flags(baseline_days, low=0.7, high=1.3):
    """Flag values outside [low, high] x the baseline mean.
    Days already flagged are left out of later baselines."""
    flagged, out = set(), []
    for i in range(14, len(series)):
        base = [series[j][1] for j in baseline_days(i)
                if j not in flagged]
        day, v = series[i]
        ratio = v / (sum(base) / len(base))
        if not low <= ratio <= high:
            flagged.add(i)
            out.append(f"{day} ({ratio:.2f}x)")
    return out

last7 = lambda i: range(i - 7, i)
same_weekday = lambda i: (i - 7, i - 14)
print("vs last-7-day mean:")
print("  ", flags(last7))
print("vs same weekday, two prior weeks:")
print("  ", flags(same_weekday))
