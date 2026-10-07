import json

SOURCE = {"2026-03-01": ['{"id":1,"amt":5}',
                         '{"id":2,"amt":7}'],
          "2026-03-02": ['{"id":3,"amt":2}',
                         '{"id":4,"amt":x}'],
          "2026-03-03": ['{"id":5,"amt":9}']}
MANIFEST = {"2026-03-01": 2, "2026-03-02": 2, "2026-03-03": 1}
flaky = {"2026-03-02": 1}            # fails once, then works

def read(day):
    if flaky.get(day, 0) > 0:
        flaky[day] -= 1
        raise TimeoutError(f"read {day} timed out")
    return SOURCE[day]

def load_day(tgt, day, tries=3):
    for attempt in range(1, tries + 1):
        try:
            lines = read(day)
            break
        except TimeoutError:             # transient: retry
            if attempt == tries:
                raise
    if len(lines) != MANIFEST[day]:      # reconcile with source
        raise RuntimeError(f"{day}: read {len(lines)} lines, "
                           f"manifest says {MANIFEST[day]}")
    good, bad = [], []
    for n, line in enumerate(lines, 1):
        try:
            good.append(json.loads(line))
        except ValueError:               # permanent: quarantine
            bad.append((day, n))
    tgt["parts"][day] = good             # replace the partition
    tgt["quarantine"][day] = bad         # replace, not append

def run(tgt, days, crash_after=None):
    for day in days:
        load_day(tgt, day)
        if day == crash_after:
            raise SystemExit(f"job killed after {day}")

days = sorted(SOURCE)
tgt = {"parts": {}, "quarantine": {}}
try:
    run(tgt, days, crash_after="2026-03-02")
except SystemExit as e:
    print(e)
run(tgt, days)                           # rerun the whole job
print({d: len(r) for d, r in tgt["parts"].items()})
print("quarantined:", [q for qs in tgt["quarantine"].values()
                       for q in qs])
clean = {"parts": {}, "quarantine": {}}
run(clean, days)                         # one uninterrupted run
print("rerun equals clean run:", json.dumps(tgt, sort_keys=True)
      == json.dumps(clean, sort_keys=True))
