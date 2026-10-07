"""Edge-case tests for Chapter 13 blocks (no real sleeping)."""
import contextlib, io, json, logging, runpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q165_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(label, got, want):
    R.append(got == want)
    if got != want: print("FAIL", label, got, want)

g = load("q165_a"); st = []
check("finally on success", (g["load"]("1", st), st), (1.0, ["try", "else", "finally"]))

g = load("q167_a")
try:
    g["read_config"]("")
except g["LoadError"] as e:
    check("chained cause kept", type(e.__cause__).__name__, "JSONDecodeError")
check("valid config", g["read_config"]('{"a": 1}'), {"a": 1})

g = load("q168_a")
check("subclass classified", g["classify"](g["RecordError"](1, "x")), "fail")
check("base pipeline error is fail? no -> bug", g["classify"](g["PipelineError"]("x")), "bug")

g = load("q169_a")
ev = g["events"]; ev.clear()
with g["staging_table"]("t"):
    pass
check("cleanup on success", ev, ["create t", "drop t"])

g = load("q171_a")
f = g["RedactFilter"]()
def red(msg, *args):
    rec = logging.LogRecord("x", logging.INFO, "", 0, msg, args, None)
    f.filter(rec); return rec.getMessage()
check("password redacted", red("password=hunter2 user=a"), "password=*** user=a")
check("case-insensitive", red("TOKEN=Abc"), "TOKEN=***")
check("args redacted", red("mail %s", "x.y@ex.co"), "mail <email>")
check("percent in value safe", red("rate is 50% and token=t1"), "rate is 50% and token=***")
check("no secret untouched", red("rows=10"), "rows=10")

g = load("q172_a")
check("2xx ok", g["classify_http"](204), "ok")
check("unknown 418 fail", g["classify_http"](418), "fail")
check("unknown exception not retried", g["classify_exc"](KeyError()), "fail")

g = load("q173_a"); retry, TE = g["retry"], g["TransientError"]
d = []
check("success first try, no sleep", (retry(lambda: 1, sleep=d.append), d), (1, []))
d = []
try:
    retry(lambda: (_ for _ in ()).throw(TE()), attempts=4, base=1, cap=3, sleep=d.append, rand=lambda: 1.0)
except TE:
    pass
check("cap respected", d, [1, 2, 3])
d = []
try:
    retry(lambda: (_ for _ in ()).throw(TE()), attempts=1, sleep=d.append)
except TE:
    check("attempts=1 no sleep", d, [])
d = []
try:
    retry(lambda: (_ for _ in ()).throw(ValueError("perm")), sleep=d.append)
except ValueError:
    check("non-retryable raised immediately", d, [])
try:
    retry(lambda: 1, attempts=0); check("attempts 0 rejected", False, True)
except ValueError:
    check("attempts 0 rejected", True, True)
d = []
try:
    retry(lambda: (_ for _ in ()).throw(TE()), attempts=5, base=0.5, cap=8, sleep=d.append, rand=lambda: 0.999999)
except TE:
    pass
check("jitter below ceiling", all(x < c for x, c in zip(d, [0.5, 1, 2, 4])), True)
d = []
try:
    retry(lambda: (_ for _ in ()).throw(TE()), attempts=3, sleep=d.append, rand=lambda: 0.0)
except TE:
    check("zero jitter allowed", d, [0.0, 0.0])

g = load("q174_a")
with contextlib.redirect_stdout(io.StringIO()):
    T = g["Target"]; t, dl = T(), []
    g["run"]([], t, dl)
    check("empty input", (t.rows, dl, t.calls), ({}, [], 1))
    t = T(fail_first=5)
    try:
        g["run"](['{"id":1,"amount":1}'], t, [], max_attempts=3)
        check("exhaustion raises", False, True)
    except g["TransientError"]:
        check("exhaustion raises", (t.calls, t.rows), (3, {}))
    t = T(); g["run"](['{"id":1,"amount":1}', '{"id":1,"amount":2}'], t, [])
    check("duplicate id last wins", t.rows[1]["amount"], 2.0)

print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
