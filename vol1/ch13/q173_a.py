import random, time

class TransientError(Exception):
    pass

def retry(func, *, attempts=5, base=0.5, cap=8.0,
          retry_on=(TransientError,), sleep=time.sleep,
          rand=random.random):
    """Call func() until it succeeds or attempts run out.
    Delay before retry n (n = 1, 2, ...) is a random value
    in [0, min(cap, base * 2 ** (n - 1))): full jitter."""
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    for n in range(1, attempts + 1):
        try:
            return func()
        except retry_on:
            if n == attempts:
                raise                        # budget exhausted
            ceiling = min(cap, base * 2 ** (n - 1))
            sleep(ceiling * rand())

calls, delays = [], []
def flaky():
    calls.append(len(calls) + 1)
    if len(calls) < 4:
        raise TransientError("503")
    return "loaded"

print(retry(flaky, sleep=delays.append, rand=lambda: 1.0))
print(calls, delays)              # ceilings: 0.5, 1, 2

delays.clear()
try:
    retry(lambda: (_ for _ in ()).throw(TransientError("down")),
          attempts=3, sleep=delays.append, rand=lambda: 0.5)
except TransientError as exc:
    print("gave up:", exc, delays)
