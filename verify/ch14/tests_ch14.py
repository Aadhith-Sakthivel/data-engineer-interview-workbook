"""Edge-case tests for Chapter 14 blocks."""
import contextlib, io, runpy, os, sys
from dataclasses import FrozenInstanceError
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q175_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(label, got, want):
    R.append(got == want)
    if got != want: print("FAIL", label, got, want)
def raises(fn, exc):
    try: fn()
    except exc: return True
    return False

g = load("q175_a"); B = g["Batch"]
src = [1, 2]; b = B(9, src); src.append(3)
check("rows copied at construction", b.size(), 2)
check("empty batch", B(1, []).size(), 0)

g = load("q176_a"); O = g["Order"]
check("bad date raises", raises(lambda: O.from_csv_row({"id": "1", "date": "2026-02-30", "total": "1"}), ValueError), True)
check("missing field raises", raises(lambda: O.from_csv_row({"id": "1"}), KeyError), True)
check("zero total valid", O.is_valid_total(0), True)

g = load("q177_a"); W = g["Watermark"]
w = W(datetime(2026, 1, 1)); w.advance(datetime(2026, 1, 1))
check("advance to same value allowed", w.value, datetime(2026, 1, 1))
check("backward raises", raises(lambda: w.advance(datetime(2025, 12, 31)), ValueError), True)
check("state unchanged after failed advance", w.value, datetime(2026, 1, 1))
check("setter blocked", raises(lambda: setattr(w, "value", datetime(2027, 1, 1)), AttributeError), True)

g = load("q178_a")
wr = g["MemoryWriter"]()
check("empty reader", g["Loader"](g["ListReader"]([]), wr).run(), 0)
check("header-only csv", g["Loader"](g["CsvReader"](["id,st"]), wr).run(), 0)
recs = [{"id": "1"}]
g["Loader"](g["ListReader"](recs), wr, lambda r: {**r, "x": 1}).run()
check("transform does not mutate input", recs, [{"id": "1"}])

g = load("q179_a"); C = g["LoadConfig"]
check("defaults", (C("t").batch_size, C("t").columns), (500, []))
check("independent default lists", C("t").columns is not C("t").columns, True)
check("eq by fields", C("t", 1) == C("t", 1), True)
check("neq different", C("t", 1) == C("t", 2), False)
check("repr", repr(C("t")), "LoadConfig(table='t', batch_size=500, columns=[])")
K = g["RunKey"]
check("frozen hashable", len({K("a", "b"), K("a", "b")}), 1)
check("frozen blocks set", raises(lambda: setattr(K("a", "b"), "job", "c"), FrozenInstanceError), True)

g = load("q180_a")
fake = g["FakeRates"]({"INR": 0.0})
check("zero rate", g["Converter"](fake).to_usd(100, "INR"), 0.0)
fresh = g["FakeRates"]({})
check("USD makes no call", (g["Converter"](fresh).to_usd(1, "USD"), fresh.calls), (1, []))
class Raising:
    def get_rate(self, c): raise TimeoutError("down")
check("client errors propagate", raises(lambda: g["Converter"](Raising()).to_usd(1, "INR"), TimeoutError), True)

g = load("q181_a"); LC, Sink, RL = g["LoaderConfig"], g["InMemorySink"], g["RecordLoader"]
check("invalid batch size", raises(lambda: LC("id", ("id",), 0), ValueError), True)
check("key must be required", raises(lambda: LC("id", ("status",)), ValueError), True)
s = Sink(); r = RL(LC("id", ("id",)), s).run([])
check("empty input", (r.loaded, r.rejected, s.batches), (0, [], 0))
s = Sink(); r = RL(LC("id", ("id", "status")), s).run([{"id": None, "status": None}])
check("all missing", r.rejected, [(None, ["id", "status"])])
s = Sink(); recs = [{"id": 1, "status": "A"}]
RL(LC("id", ("id", "status")), s).run(recs); s.rows[1]["status"] = "Z"
check("sink holds copies", recs[0]["status"], "A")
s = Sink(); RL(LC("id", ("id",), batch_size=3), s).run([{"id": i} for i in range(7)])
check("batch count", s.batches, 3)

print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
