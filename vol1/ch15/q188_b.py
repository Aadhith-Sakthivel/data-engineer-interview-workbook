from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

started = []
gate = threading.Event()

def task(i):
    started.append(i)
    if i == 0:
        raise ValueError("task 0 failed")
    gate.wait(1.0)
    return i

with ThreadPoolExecutor(max_workers=2) as ex:
    futures = [ex.submit(task, i) for i in range(10)]
    try:
        for f in as_completed(futures):
            f.result()                 # re-raises the error
    except ValueError as exc:
        print("first failure:", exc)
        ex.shutdown(wait=False, cancel_futures=True)
        gate.set()
print("some cancelled:", any(f.cancelled() for f in futures))
print("started fewer than 10:", len(started) < 10)
