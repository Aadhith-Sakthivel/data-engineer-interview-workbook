"""Edge-case tests for Chapter 11 blocks."""
import contextlib, io, runpy, os, sys, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q144_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(label, got, want):
    R.append(got == want)
    if got != want: print("FAIL", label, got, want)

# Q144 paginated iterator
g = load("q144_a")
Api, OrderIds = g["FakeOrdersApi"], g["OrderIds"]
class EmptyApi(Api):
    PAGES = {None: ([], None)}
check("empty api", list(OrderIds(EmptyApi())), [])
class GapApi(Api):
    PAGES = {None: ([], "p2"), "p2": ([7], None)}
check("empty first page then data", list(OrderIds(GapApi())), [7])
a = Api(); it = OrderIds(a); list(it)
check("exhausted stays exhausted", (list(it), a.calls), ([], 3))

# Q145 generator laziness and exhaustion
with contextlib.redirect_stdout(io.StringIO()):
    g = load("q145_a"); p = g["parse_lines"]
    gen = p([])
    check("empty generator", list(gen), [])
    gen = p(["1,a"])
    check("one record then exhausted", (list(gen), list(gen)), ([(1, "a")], []))
    bad = p(["1,a", "oops", "3,c"])
    got = [next(bad)]
    try:
        next(bad)
    except ValueError:
        got.append("ValueError")
    check("malformed raises at that record", got, [(1, "a"), "ValueError"])
    check("generator finished after error", list(bad), [])

# Q148 JSONL reader
g = load("q148_a")
rj = g["read_jsonl"]
d = tempfile.mkdtemp()
def w(text):
    p = os.path.join(d, "t.jsonl")
    with open(p, "w", encoding="utf-8") as f: f.write(text)
    return p
errs = []
check("empty file", (list(rj(w(""), errs)), errs), ([], []))
errs = []
check("only blanks", (list(rj(w("\n  \n"), errs)), errs), ([], []))
errs = []
check("no trailing newline", list(rj(w('{"a": 1}'), errs)), [{"a": 1}])
errs = []
list(rj(w('{"a": 1}\n{bad\n[1]\n'), errs))
check("malformed line number", [e[0] for e in errs], [2])
errs = []
check("utf-8 text", list(rj(w('{"n": "Jos\\u00e9"}\n'), errs)), [{"n": "José"}])

# Q149 chunk boundaries
g = load("q149_a"); ch = g["chunked"]
for label, data, size, want in [
    ("empty", [], 3, []), ("exact multiple", range(6), 3, [[0,1,2],[3,4,5]]),
    ("size 1", "ab", 1, [["a"], ["b"]]), ("size > len", [1], 5, [[1]]),
    ("remainder", range(5), 2, [[0,1],[2,3],[4]]),
]:
    check("chunk " + label, list(ch(data, size)), want)
try:
    list(ch([1], 0)); check("size 0 raises", False, True)
except ValueError:
    check("size 0 raises", True, True)
src = iter(range(5))
chunks = ch(src, 2)
next(chunks)
check("one-shot source consumed once", list(src), [2, 3, 4])

# Q150 cleanup on early stop and on error
g = load("q150_a")
log = []
s = g["read_source"](["a", "b"], log)
next(s); s.close()
check("finally on close", log, ["opened", "read", "closed"])
log = []
s = g["read_source"](["a", "b"], log)
try:
    for x in s:
        raise RuntimeError("consumer failed")
except RuntimeError:
    s.close()
check("finally after consumer error", log[-1], "closed")
log = []
rej = []
out = list(g["validate"](g["parse"](g["read_source"]([], log), rej), rej))
check("empty pipeline", (out, rej, log), ([], [], ["opened", "closed"]))
log, rej = [], []
out = list(g["validate"](g["parse"](g["read_source"](["x", "{}"], log), rej), rej))
check("all rejected", rej, [(1, "bad json"), (2, "bad amount")])

# Q151 groupby needs sorting; islice on infinite
from itertools import count, islice
check("islice count", list(islice(count(5), 0)), [])

# Q152 summarize on edge files
g = load("q152_a"); sm = g["summarize"]
check("empty file", sm(w("")), ({}, {}, 0))
check("all bad", sm(w('{"country": "IN", "amount": null}\n'))[2], 1)
check("int amount accepted", sm(w('{"country": "IN", "amount": 2}\n'))[0], {"IN": 2.0})

print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
