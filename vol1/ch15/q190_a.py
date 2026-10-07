import asyncio, json
from concurrent.futures import ProcessPoolExecutor

PAGES = {n: [json.dumps({"id": n * 10 + k, "amount": k + 0.5})
             for k in range(5)] for n in range(8)}

async def fetch_page(n, sem):              # I/O: async, bounded
    async with sem:
        await asyncio.sleep(0.01)
        return PAGES[n]

def transform(lines):                      # CPU: in a process
    rows = [json.loads(line) for line in lines]
    return [(r["id"], round(r["amount"] * 1.18, 2))
            for r in rows]

async def pipeline(pages, pool, max_fetch=3):
    sem = asyncio.Semaphore(max_fetch)
    loop = asyncio.get_running_loop()
    fetched = await asyncio.gather(
        *(fetch_page(n, sem) for n in pages))
    transformed = await asyncio.gather(
        *(loop.run_in_executor(pool, transform, p)
          for p in fetched))
    target = {}                            # single writer
    for rows in transformed:
        for key, value in rows:
            target[key] = value
    return target

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as pool:
        result = asyncio.run(pipeline(range(8), pool))
    print(len(result), result[0], result[74])
