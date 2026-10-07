import asyncio, time

async def fetch(order_id):
    await asyncio.sleep(0.1)           # stands in for I/O
    return {"id": order_id, "status": "OK"}

async def fetch_blocking(order_id):
    time.sleep(0.1)                    # blocks the event loop!
    return {"id": order_id, "status": "OK"}

async def run(fn, n):
    start = time.perf_counter()
    results = await asyncio.gather(*(fn(i) for i in range(n)))
    return results, time.perf_counter() - start

results, t_async = asyncio.run(run(fetch, 10))
_, t_blocking = asyncio.run(run(fetch_blocking, 10))
print([r["id"] for r in results])      # input order kept
print("awaiting overlapped (<0.5 s):", t_async < 0.5)
print("blocking call serialized (>=1 s):", t_blocking >= 1.0)
