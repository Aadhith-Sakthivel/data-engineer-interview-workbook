import math, statistics

class RunningStats:
    """One pass, constant memory: count, min, max, mean and
    sample variance (Welford's method)."""
    def __init__(self):
        self.n, self.mean, self._m2 = 0, 0.0, 0.0
        self.min = self.max = None
    def add(self, x):
        self.n += 1
        delta = x - self.mean
        self.mean += delta / self.n
        self._m2 += delta * (x - self.mean)
        self.min = x if self.min is None else min(self.min, x)
        self.max = x if self.max is None else max(self.max, x)
    @property
    def variance(self):
        return self._m2 / (self.n - 1) if self.n > 1 else None

def amounts():                            # a one-shot stream
    for n in range(1, 100_001):
        yield (n * 37) % 500 / 4

stats = RunningStats()
for x in amounts():
    stats.add(x)
data = list(amounts())                    # check only
print(stats.n, stats.min, stats.max, round(stats.mean, 6))
print(math.isclose(stats.variance, statistics.variance(data),
                   rel_tol=1e-9))
print(RunningStats().variance, RunningStats().min)
