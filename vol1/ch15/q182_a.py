import os, time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import ProcessPoolExecutor

def cpu_task(n):                       # pure computation
    total = 0
    for i in range(n):
        total += i * i
    return total

def io_task(x):                        # waits, like I/O
    time.sleep(0.2)
    return x

def timed(fn):
    start = time.perf_counter()
    fn()
    return time.perf_counter() - start

if __name__ == "__main__":
    N, W = 3_000_000, 4
    seq = timed(lambda: [cpu_task(N) for _ in range(W)])
    with ThreadPoolExecutor(W) as ex:
        thr = timed(lambda: list(ex.map(cpu_task, [N] * W)))
    with ProcessPoolExecutor(W) as ex:
        prc = timed(lambda: list(ex.map(cpu_task, [N] * W)))
    io_seq = timed(lambda: [io_task(i) for i in range(8)])
    with ThreadPoolExecutor(8) as ex:
        io_thr = timed(lambda: list(ex.map(io_task, range(8))))
    print("CPUs:", os.cpu_count())
    print("CPU-bound, threads >1.3x faster:", seq / thr > 1.3)
    print("CPU-bound, processes >1.5x faster:", seq / prc > 1.5)
    print("I/O-bound, threads >4x faster:", io_seq / io_thr > 4)
