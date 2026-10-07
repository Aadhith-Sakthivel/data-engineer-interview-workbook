import threading
from concurrent.futures import ThreadPoolExecutor

class SafeCounter:
    def __init__(self):
        self.value = 0
        self._lock = threading.Lock()
    def add(self, n=1):
        with self._lock:               # one atomic update
            current = self.value
            self.value = current + n

counter = SafeCounter()
with ThreadPoolExecutor(8) as ex:
    for _ in range(10_000):
        ex.submit(counter.add)
print(counter.value)

def count_rows(chunk):                 # no shared state at all
    return sum(1 for _ in chunk)

chunks = [range(0, 2500), range(2500, 7000), range(7000, 10000)]
with ThreadPoolExecutor(3) as ex:
    print(sum(ex.map(count_rows, chunks)))
