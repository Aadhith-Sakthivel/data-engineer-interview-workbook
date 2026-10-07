"""Edge-case tests for Chapter 15 (no network, deterministic)."""
import asyncio, contextlib, io, os, runpy, sys, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q186_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(label, got, want):
    R.append(got == want)
    if got != want: print("FAIL", label, got, want)

# Shared state: forced interleaving loses an update; lock prevents it
g = load("q186_a"); SC = g["SafeCounter"]
c = SC(); b = threading.Barrier(2)
def locked_add():
    b.wait(); c.add()
ts = [threading.Thread(target=locked_add) for _ in range(2)]
[t.start() for t in ts]; [t.join() for t in ts]
check("lock: no lost update", c.value, 2)
check("empty chunks", sum(ThreadPoolExecutor(2).map(g["count_rows"], [])), 0)

# Ordering: map and gather keep input order
with ThreadPoolExecutor(4) as ex:
    check("executor.map ordered", list(ex.map(lambda x: x, range(20))), list(range(20)))
async def delayed(i):
    await asyncio.sleep((5 - i) * 0.001); return i
async def gather_all():
    return await asyncio.gather(*(delayed(i) for i in range(5)))
check("gather ordered despite finish order", asyncio.run(gather_all()), [0, 1, 2, 3, 4])

# Exception propagation
with ThreadPoolExecutor(1) as ex:
    f = ex.submit(lambda: 1 / 0)
    try:
        f.result(); check("future re-raises", False, True)
    except ZeroDivisionError:
        check("future re-raises", True, True)
async def boom(): raise KeyError("k")
async def fine(): return 1
async def both():
    return await asyncio.gather(boom(), fine(), return_exceptions=True)
res = asyncio.run(both())
check("return_exceptions keeps results", (type(res[0]).__name__, res[1]), ("KeyError", 1))

# Cancellation and cleanup (TaskGroup)
g = load("q188_a")
check("cleanup ran for all three", sum("cleanup" in l for l in g["log"]), 3)
check("sibling cancelled", "c cancelled" in g["log"], True)

# Boundedness: semaphore limits peak; queue stays bounded
g = load("q189_a")
api = g["FakeApi"](limit=100)
asyncio.run(g["fetch_all"](api, range(30), 4))
check("semaphore bounds peak", api.peak <= 4, True)
api = g["FakeApi"]()
check("empty id list", asyncio.run(g["fetch_all"](api, [], 3)), [])
g = load("q187_a")
check("bounded queue", max(g["seen_sizes"]) <= 3, True)
check("all items processed once", sorted(g["done"]), [i * 10 for i in range(20)])

# Q190 pipeline: empty input and determinism
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    sys.path.insert(0, CODE)
    import q190_a
    g = vars(q190_a)
    with ProcessPoolExecutor(2) as pool:
        check("pipeline empty", asyncio.run(g["pipeline"]([], pool)), {})
        r1 = asyncio.run(g["pipeline"](range(8), pool))
        r2 = asyncio.run(g["pipeline"](range(8), pool))
    check("pipeline deterministic", r1 == r2 and len(r1) == 40, True)
    try:
        g["transform"](["not json"]); check("transform bad input raises", False, True)
    except ValueError:
        check("transform bad input raises", True, True)
    print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
