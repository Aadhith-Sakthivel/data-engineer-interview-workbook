"""Checks for the Chapter 17 simulations."""
import contextlib, io, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q207_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(name, cond): R.append((name, bool(cond)))

g = load("q207_a")
t = []; g["load_append"](t, "2026-03-01"); g["load_append"](t, "2026-03-01")
check("207 append duplicates on replay", len(t) == 4)
t = []; g["load_overwrite"](t, "2026-03-01"); once = list(t)
g["load_overwrite"](t, "2026-03-01")
check("207 overwrite idempotent", t == once)
t = []; g["load_overwrite"](t, "2026-03-09")
check("207 empty source day", t == [])
b = g["backfill"]([], ["2026-03-02", "2026-03-01"])
b2 = g["backfill"](list(b), ["2026-03-01", "2026-03-02"])
check("207 backfill order-independent rows", sorted(map(str, b)) == sorted(map(str, b2)))

g = load("q208_a"); C = g["CONTRACT"]; chk = g["check"]
check("208 identical ok", chk(C, dict(C)) == (True, []))
check("208 int widening flagged (strict)", not chk(C, {**C, "order_id": ("bigint", False)})[0])
check("208 nullable->required ok", chk(C, {**C, "country": ("str", False)})[0])
check("208 empty proposed breaks all", len(chk(C, {})[1]) == 3)

g = load("q210_a"); run = g["run"]
ref = {"done": [], "target": {}, "quarantine": []}; run(ref)
for f in ["f1", "f2", "f3"]:
    st = {"done": [], "target": {}, "quarantine": []}
    try: run(st, crash_after_write=f)
    except RuntimeError: pass
    run(st)
    check(f"210 crash after {f} recovers", st == ref)
st = {"done": [], "target": {}, "quarantine": []}; run(st); run(st)
check("210 rerun after success no-op", st == ref)
check("210 quarantine once", ref["quarantine"] == [("f1", 2, "JSONDecodeError")])

for n, ok in R: print(("PASS" if ok else "FAIL"), n)
v = sys.version.split()[0]
print(v, "tests:", len(R), "passed:", sum(ok for _, ok in R))
