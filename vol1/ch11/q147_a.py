import tracemalloc

def peak_bytes(fn):
    tracemalloc.start()
    result = fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, peak

N = 1_000_000
total_list, peak_list = peak_bytes(
    lambda: sum([n * 2 for n in range(N)]))
total_gen, peak_gen = peak_bytes(
    lambda: sum(n * 2 for n in range(N)))

print(total_list == total_gen)
print(f"list:      {peak_list / 1e6:.1f} MB peak")
print(f"generator: under 1 KB: {peak_gen < 1_000}")
