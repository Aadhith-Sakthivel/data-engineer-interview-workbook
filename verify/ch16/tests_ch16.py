"""Table-driven tests for Chapter 16. Prints a matrix row per case:
problem | case | expected | actual | PASS/FAIL (to tests_ch16_matrix.txt)."""
import contextlib, io, os, runpy, sys
from datetime import date
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q191_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
rows = []
def case(problem, name, actual_fn, expected):
    try:
        actual = actual_fn()
    except Exception as exc:
        actual = f"{type(exc).__name__}"
    rows.append((problem, name, expected, actual, actual == expected))

p = load("q191_a")["parse_orders"]
case(191, "empty", lambda: p([]), ([], []))
case(191, "blank lines only", lambda: p(["", ""]), ([], []))
case(191, "singleton", lambda: p(["1|2026-01-01|0"])[0], [(1, date(2026, 1, 1), Decimal("0"))])
case(191, "unicode digit id", lambda: p(["١|2026-01-01|1"])[1], [(1, "bad id '١'")])
case(191, "NaN amount", lambda: p(["1|2026-01-01|NaN"])[1], [(1, "bad amount 'NaN'")])
case(191, "too many fields", lambda: p(["1|2|3|4"])[1], [(1, "4 fields, need 3")])
case(191, "quoted pipe in field", lambda: p(['"1|2"|2026-01-01|1'])[1], [(1, "bad id '1|2'")])

d = load("q192_a")["dedupe_latest"]
E = lambda s, o, t, q, st: {"source": s, "order_id": o, "ts": t, "seq": q, "status": st}
case(192, "empty", lambda: d([]), [])
case(192, "singleton", lambda: [e["status"] for e in d([E("a", 1, "1", 1, "X")])], ["X"])
case(192, "exact duplicates", lambda: len(d([E("a", 1, "1", 1, "X")] * 3)), 1)
case(192, "tie on ts -> higher seq", lambda: d([E("a", 1, "1", 2, "B"), E("a", 1, "1", 1, "A")])[0]["status"], "B")
case(192, "order independent", lambda: d([E("a", 1, "2", 1, "N"), E("a", 1, "1", 9, "O")])[0]["status"], "N")
case(192, "reverse-sorted input", lambda: [e["order_id"] for e in d([E("a", 3, "1", 1, ""), E("a", 2, "1", 1, ""), E("a", 1, "1", 1, "")])], [1, 2, 3])

t = load("q193_a")["totals_by_country"]
case(193, "empty", lambda: t([]), ({}, 0))
case(193, "all missing amounts", lambda: t([{"country": "IN", "amount": None}]), ({}, 1))
case(193, "zero amount counted", lambda: t([{"country": "IN", "amount": 0}]), ({"IN": (1, Decimal("0"))}, 0))
case(193, "blank country", lambda: list(t([{"country": " ", "amount": 1}])[0]), ["UNKNOWN"])

g = load("q194_a"); tk, tt = g["top_k"], g["top_k_with_ties"]
O = lambda pairs: [{"order_id": i, "amount": a} for i, a in pairs]
case(194, "empty", lambda: tk([], 2), [])
case(194, "k > n", lambda: [o["order_id"] for o in tk(O([(1, 5)]), 3)], [1])
case(194, "negative k", lambda: tk(O([(1, 5)]), -1), [])
case(194, "all ties", lambda: [o["order_id"] for o in tk(O([(3, 1), (1, 1), (2, 1)]), 2)], [1, 2])
case(194, "ties dense policy", lambda: [o["order_id"] for o in tt(O([(3, 1), (1, 1), (2, 1)]), 1)], [1, 2, 3])
case(194, "sorted vs reversed same", lambda: tk(O([(1, 3), (2, 2), (3, 1)]), 2) == tk(O([(3, 1), (2, 2), (1, 3)]), 2), True)

mw = load("q195_a")["merge_windows"]
case(195, "empty", lambda: mw([]), [])
case(195, "touching merge", lambda: mw([(1, 2), (2, 3)]), [(1, 3)])
case(195, "gap kept", lambda: mw([(1, 2), (3, 4)]), [(1, 2), (3, 4)])
case(195, "contained", lambda: mw([(1, 10), (2, 3)]), [(1, 10)])
case(195, "reverse sorted", lambda: mw([(5, 6), (3, 5), (1, 3)]), [(1, 6)])
case(195, "duplicates", lambda: mw([(1, 2), (1, 2)]), [(1, 2)])
case(195, "invalid window", lambda: mw([(2, 1)]), "ValueError")

g = load("q196_a"); md, ms = g["missing_dates"], g["missing_seq"]
case(196, "single day present", lambda: md([date(2026, 1, 1)], date(2026, 1, 1), date(2026, 1, 1)), [])
case(196, "leap day boundary", lambda: md([], date(2028, 2, 28), date(2028, 3, 1)), [date(2028, 2, 28), date(2028, 2, 29), date(2028, 3, 1)])
case(196, "start after end", lambda: md([], date(2026, 1, 2), date(2026, 1, 1)), "ValueError")
case(196, "seq empty range", lambda: ms([1, 2], 5, 4), [])
case(196, "seq none seen", lambda: ms([], 1, 3), [1, 2, 3])

fl = load("q197_a")["flatten"]
case(197, "empty dict", lambda: fl({}), {})
case(197, "scalar root", lambda: fl(5, "v"), {"v": 5})
case(197, "nested empty list", lambda: fl({"a": []}), {"a": []})
case(197, "list of lists", lambda: fl({"m": [[1], [2, 3]]}), {"m[0][0]": 1, "m[1][0]": 2, "m[1][1]": 3})
case(197, "collision", lambda: fl({"a.b": 1, "a": {"b": 2}}), "ValueError")
case(197, "non-string keys", lambda: fl({1: {2: "x"}}), {"1.2": "x"})

RS = load("q198_a")["RunningStats"]
def stats_of(xs):
    s = RS()
    for x in xs: s.add(x)
    return (s.n, s.min, s.max, s.mean, s.variance)
case(198, "empty", lambda: stats_of([]), (0, None, None, 0.0, None))
case(198, "single", lambda: stats_of([4.0]), (1, 4.0, 4.0, 4.0, None))
case(198, "two values", lambda: stats_of([1.0, 3.0]), (2, 1.0, 3.0, 2.0, 2.0))
case(198, "constant", lambda: stats_of([7.0] * 5)[4], 0.0)
case(198, "one-shot iterator", lambda: stats_of(iter([1.0, 2.0, 3.0]))[3], 2.0)

rc = load("q199_a")["reconcile"]
case(199, "both empty", lambda: rc([], []), {"missing_in_target": [], "missing_in_source": [], "mismatched": [], "duplicates": []})
case(199, "None vs missing field", lambda: rc([{"id": 1, "x": None}], [{"id": 1}])["mismatched"], [])
case(199, "None vs value", lambda: rc([{"id": 1, "x": None}], [{"id": 1, "x": 0}])["mismatched"], [(1, "x", None, 0)])
case(199, "int vs float equal", lambda: rc([{"id": 1, "x": 1}], [{"id": 1, "x": 1.0}])["mismatched"], [])
case(199, "float beyond tolerance", lambda: len(rc([{"id": 1, "x": 1.0}], [{"id": 1, "x": 1.001}])["mismatched"]), 1)

run = load("q200_a")["run"]
case(200, "empty", lambda: run([]), ({}, {"kept": 0}, []))
case(200, "all rejected", lambda: run(["x|IN|2026-01-01|1", "1|IN|2026-01-01"])[1], {"read": 2, "rejected": 2, "kept": 0})
case(200, "later ts wins", lambda: run(["1|IN|2026-01-02|1", "1|IN|2026-01-01|2"])[0], {"IN": Decimal("1")})
case(200, "equal ts later line wins", lambda: run(["1|IN|2026-01-01|1", "1|IN|2026-01-01|2"])[0], {"IN": Decimal("2")})
case(200, "bad time rejected", lambda: run(["1|IN|03/01/2026|1"])[2], [(1, "bad time '03/01/2026'")])
case(200, "mixed-format ts compared as times", lambda: run(["1|IN|2026-01-01T08:00|1", "1|IN|2026-01-01 09:00|2"])[0], {"IN": Decimal("2")})
case(200, "negative allowed? (refund)", lambda: run(["1|IN|2026-01-01|-5"])[0], {"IN": Decimal("-5")})

with open(os.path.join(HERE, f"tests_ch16_matrix_{sys.version_info.minor}.txt"), "w") as f:
    for r in rows:
        f.write(" | ".join(map(str, (r[0], r[1], repr(r[2]), repr(r[3]), "PASS" if r[4] else "FAIL"))) + "\n")
fails = [r for r in rows if not r[4]]
for r in fails: print("FAIL", r)
print(sys.version.split()[0], "cases:", len(rows), "passed:", len(rows) - len(fails))
