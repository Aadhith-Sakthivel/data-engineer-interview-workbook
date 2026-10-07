"""Edge-case tests for Chapter 10 blocks."""
import contextlib, io, runpy, os, sys, inspect
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q133_a.py")) \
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

g = load("q133_a")
check("net_total None", g["net_total"](10, None), 10)
check("net_total 0 discount", g["net_total"](10, 0), 10)
check("load_batch empty", g["load_batch"]([]), 0)
check("kw-only enforced", raises(lambda: g["load_batch"]([], True), TypeError), True)
check("kw-only in signature",
      str(inspect.signature(g["load_batch"])), "(rows, *, dry_run=False)")

g = load("q134_a")
check("no columns", g["load"]("t"), "SELECT * FROM t")
check("missing table arg", raises(lambda: g["load"](), TypeError), True)
check("where empty string", g["load"]("t", where=""), "SELECT * FROM t")

g = load("q135_a")
bad = g["add_tag_bad"]
check("default shared across calls", bad("z")[-1] == "z" and len(bad.__defaults__[0]) >= 3, True)
good = g["add_tag"]
check("fresh default each call", (good("a"), good("a")), (["a"], ["a"]))
check("explicit None", good("a", None), ["a"])

check("zip empty", dict(zip([], [])), {})
check("zip strict equal", list(zip([1], [2], strict=True)), [(1, 2)])
check("zip strict longer 2nd",
      raises(lambda: list(zip([1], [2, 3], strict=True)), ValueError), True)
check("enumerate start", list(enumerate("ab", start=1)), [(1, "a"), (2, "b")])

it = map(int, ["1", "2"])
check("map one-shot", (list(it), list(it)), ([1, 2], []))
check("filter None drops falsy", list(filter(None, ["", "0", 0, None, "a"])), ["0", "a"])

calls = []
def f(x):
    calls.append(x); return x
check("all short-circuit", (all(f(x) for x in [1, 0, 1]), calls), (False, [1, 0]))
check("all empty", all([]), True)
check("any empty", any([]), False)
g = load("q138_a")
check("batch_ok empty", g["batch_ok"]([]), False)
check("batch_ok good", g["batch_ok"]([{"total": 0}]), True)

g = load("q139_a")
key = g["by_country_then_total_desc"]
check("sort empty", sorted([], key=key), [])
check("stable ties by id",
      [o["id"] for o in sorted([{"id": 2, "country": "IN", "total": 1.0},
                                 {"id": 1, "country": "IN", "total": 1.0}], key=key)], [1, 2])
check("all None totals", [o["id"] for o in sorted(
    [{"id": 2, "country": "X", "total": None}, {"id": 1, "country": "X", "total": None}],
    key=key)], [1, 2])

g = load("q140_a")
rc = g["make_range_check"]
check("range lower incl", rc(1, 32)(1), True)
check("range upper excl", rc(1, 32)(32), False)
check("independent closures", (rc(0, 5)(3), rc(5, 9)(3)), (True, False))
c1, c2 = g["make_counter"](), g["make_counter"]()
c1(); c1()
check("counters independent", (c1(), c2()), (3, 1))
fs = [lambda: i for i in range(3)]
check("late binding", [h() for h in fs], [2, 2, 2])

g = load("q141_a")
dec = g["count_calls"]
@dec
def ident(x, *, y=0):
    """doc"""
    return x + y
check("returns value", ident(1, y=2), 3)
check("kwargs forwarded", ident(1), 1)
check("metadata", (ident.__name__, ident.__doc__, ident.calls), ("ident", "doc", 2))
check("wrapped attr", ident.__wrapped__(5), 5)
check("exception propagates", raises(lambda: ident("a", y=1), TypeError), True)
check("calls counted even on error", ident.calls, 3)

g = load("q142_a")
loaded, rej = g["load"]([])
check("capstone empty", (loaded, rej), ([], []))
loaded, rej = g["load"]([{"id": 9, "status": None, "total": 1.0}])
check("None status rejected", rej, [(9, ["status is required"])])
loaded, rej = g["load"]([{"id": 8, "status": "Delivered", "total": 0.0,
                          "discount": None}])
check("case normalized, None discount", (loaded[0]["status"], loaded[0]["net"]), ("DELIVERED", 0.0))
loaded, rej = g["load"]([{"id": 7, "status": "new"}])
check("missing total key", rej, [(7, ["total is required"])])

print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
