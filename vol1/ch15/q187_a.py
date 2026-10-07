import queue, threading

work = queue.Queue(maxsize=3)          # bounded buffer
done, seen_sizes = [], []
STOP = object()

def producer(n):
    for i in range(n):
        work.put(i)                    # blocks while full
        seen_sizes.append(work.qsize())
    for _ in range(2):
        work.put(STOP)                 # one per consumer

def consumer():
    while (item := work.get()) is not STOP:
        done.append(item * 10)
        work.task_done()
    work.task_done()

workers = [threading.Thread(target=consumer) for _ in range(2)]
for w in workers:
    w.start()
producer(20)
for w in workers:
    w.join()
print(len(done), sorted(done)[:5])
print("queue never above 3:", max(seen_sizes) <= 3)
