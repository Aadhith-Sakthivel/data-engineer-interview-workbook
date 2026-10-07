import threading

class Counter:
    def __init__(self):
        self.value = 0

def unsafe_increment(counter, barrier):
    current = counter.value          # 1. read
    barrier.wait()                   # both threads have read
    counter.value = current + 1      # 2. write: one update lost

counter, barrier = Counter(), threading.Barrier(2)
threads = [threading.Thread(target=unsafe_increment,
                            args=(counter, barrier))
           for _ in range(2)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("expected 2, got", counter.value)
