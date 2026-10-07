import itertools, sys

print(sys.version_info >= (3, 12),
      hasattr(itertools, "batched"))
if hasattr(itertools, "batched"):
    print(list(itertools.batched(range(10), 4)))
