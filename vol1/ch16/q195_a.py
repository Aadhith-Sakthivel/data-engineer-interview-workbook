def merge_windows(windows):
    """Merge half-open [start, end) windows that overlap or
    touch. Input order does not matter."""
    merged = []
    for start, end in sorted(windows):
        if start >= end:
            raise ValueError(f"empty window {(start, end)}")
        if merged and start <= merged[-1][1]:   # overlap/touch
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(w) for w in merged]

windows = [(9, 11), (1, 3), (2, 4), (4, 5), (12, 13), (10, 12)]
print(merge_windows(windows))
print(merge_windows([]), merge_windows([(1, 2)]))
try:
    merge_windows([(3, 3)])
except ValueError as exc:
    print("ValueError:", exc)
