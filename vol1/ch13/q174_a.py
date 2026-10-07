import json, logging, sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                    format="%(levelname)s %(message)s")
log = logging.getLogger("orders_job")

class TransientError(Exception):
    pass

class Target:
    """Keyed store: writing the same id twice is harmless."""
    def __init__(self, fail_first=0):
        self.rows, self.calls = {}, 0
        self.fail_first = fail_first
    def upsert(self, batch):
        self.calls += 1
        if self.calls <= self.fail_first:
            raise TransientError("target busy")
        for r in batch:
            self.rows[r["id"]] = r

def run(lines, target, dead_letters, max_attempts=3):
    good = []
    for n, line in enumerate(lines, start=1):
        try:
            rec = json.loads(line)
            good.append({"id": int(rec["id"]),
                         "amount": float(rec["amount"])})
        except (ValueError, KeyError, TypeError) as exc:
            dead_letters.append({"line": n,
                                 "error": type(exc).__name__})
    for attempt in range(1, max_attempts + 1):
        try:
            target.upsert(good)
            break
        except TransientError as exc:
            log.warning("attempt %d failed: %s", attempt, exc)
            if attempt == max_attempts:
                raise
    log.info("run done: read=%d loaded=%d dead=%d", len(lines),
             len(good), len(dead_letters))

lines = ['{"id": 1, "amount": 10}', '{"id": 2}', 'oops',
         '{"id": 3, "amount": "7.5"}']
target, dlq = Target(fail_first=1), []
run(lines, target, dlq)
run(lines, target, [])              # rerun: same end state
print(sorted(target.rows), target.calls)
for d in dlq:
    print(d["line"], d["error"])
