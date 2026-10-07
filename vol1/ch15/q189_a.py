import asyncio, random

class FakeApi:
    """Answers 429 when more than 3 calls are in flight."""
    def __init__(self, limit=3):
        self.limit, self.active, self.peak = limit, 0, 0
        self.rejections = 0
    async def get(self, i):
        self.active += 1
        self.peak = max(self.peak, self.active)
        try:
            await asyncio.sleep(0.01)
            if self.active > self.limit:
                self.rejections += 1
                return 429, None
            return 200, i * 2
        finally:
            self.active -= 1

async def fetch_all(api, ids, max_in_flight, attempts=5):
    sem = asyncio.Semaphore(max_in_flight)
    rng = random.Random(7)                 # seeded: repeatable
    async def one(i):
        for n in range(attempts):
            async with sem:
                status, body = await api.get(i)
            if status == 200:
                return body
            await asyncio.sleep(0.01 * 2 ** n * rng.random())
        return None                        # gave up
    return await asyncio.gather(*(one(i) for i in ids))

for limit in (10, 3):
    api = FakeApi()
    results = asyncio.run(fetch_all(api, range(20), limit))
    print(f"in_flight<={limit}: peak={api.peak}, "
          f"any 429s: {api.rejections > 0}")
print("all 20 succeeded at limit 3:",
      all(r is not None for r in results))
