import asyncio

log = []

async def step(name, delay, fail=False):
    try:
        await asyncio.sleep(delay)
        if fail:
            raise ValueError(f"{name} failed")
        log.append(f"{name} done")
    except asyncio.CancelledError:
        log.append(f"{name} cancelled")
        raise                          # let cancellation finish
    finally:
        log.append(f"{name} cleanup")

async def main():
    try:
        async with asyncio.TaskGroup() as tg:     # Python 3.11+
            tg.create_task(step("a", 0.01))
            tg.create_task(step("b", 0.02, fail=True))
            tg.create_task(step("c", 1.0))
    except* ValueError as group:
        log.append(f"caught: {group.exceptions[0]}")

asyncio.run(main())
for line in log:
    print(line)
