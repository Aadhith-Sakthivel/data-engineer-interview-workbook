"""Edge-case tests for Chapter 12 Python blocks."""
import contextlib, csv, gzip, io, json, os, runpy, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q156_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(n):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, n + ".py"))
R = []
def check(label, got, want):
    R.append(got == want)
    if got != want: print("FAIL", label, got, want)
d = tempfile.mkdtemp()

# CSV: empty file, header only, quoting, NULL vs empty, encoding
p = os.path.join(d, "e.csv"); open(p, "w").close()
with open(p, newline="", encoding="utf-8") as f:
    r = csv.DictReader(f); check("empty csv rows", list(r), []); check("empty csv header", r.fieldnames, None)
with open(p, "w", newline="", encoding="utf-8") as f:
    f.write("a,b\n")
with open(p, newline="", encoding="utf-8") as f:
    check("header only", list(csv.DictReader(f)), [])
buf = io.StringIO(); w = csv.writer(buf)
w.writerow(["x", None, "", 'q"uote', "a\nb"])
check("None written as empty", buf.getvalue(), 'x,,,"q""uote","a\nb"\r\n')
check("round trip loses None", next(csv.reader(io.StringIO(buf.getvalue()))), ["x", "", "", 'q"uote', "a\nb"])
with open(p, "wb") as f:
    f.write("name\nJos\u00e9\n".encode("latin-1"))
try:
    with open(p, encoding="utf-8", newline="") as f: list(csv.reader(f))
    check("latin-1 read as utf-8 raises", False, True)
except UnicodeDecodeError:
    check("latin-1 read as utf-8 raises", True, True)
with open(p, encoding="latin-1", newline="") as f:
    check("latin-1 read correctly", list(csv.reader(f))[1], ["Jos\u00e9"])
with open(p, encoding="utf-8", errors="replace", newline="") as f:
    check("errors=replace hides it", "\ufffd" in f.read(), True)

# Q154 duplicate header / restkey / short rows
rd = csv.DictReader(io.StringIO("k,k\n1,2\n"))
check("dup header last wins", next(rd), {"k": "2"})
rd = csv.DictReader(io.StringIO("a,b\n1\n"), restval="MISSING")
check("restval", next(rd), {"a": "1", "b": "MISSING"})

# Q155/156 JSON
g = load("q156_a"); re_ = g["read_events"]
check("empty jsonl", re_([]), ([], []))
check("blank lines only", re_(["", "  "]), ([], []))
check("truncated", re_(['{"a": 1']), ([], [(1, "JSONDecodeError", "Expecting ',' delimiter")]))
check("dup nested key", re_(['{"a": {"b": 1, "b": 2}}'])[1][0][2], "duplicate keys ['b']")
check("scalar line", re_(["42"])[1][0][2], "not a JSON object")
check("null value kept", re_(['{"a": null}'])[0], [{"a": None}])
check("NaN accepted by default", json.loads('{"x": NaN}')["x"] != json.loads('{"x": NaN}')["x"], True)
try:
    json.loads('{"x": NaN}', parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
    check("NaN rejectable", False, True)
except ValueError:
    check("NaN rejectable", True, True)

# Q160 compression
gz = os.path.join(d, "t.gz")
with gzip.open(gz, "wt", encoding="utf-8") as f: f.write("")
with gzip.open(gz, "rt", encoding="utf-8") as f:
    check("empty gzip", f.read(), "")
open(gz, "wb").write(b"not gzip")
try:
    with gzip.open(gz, "rt") as f: f.read()
    check("non-gzip raises", False, True)
except gzip.BadGzipFile:
    check("non-gzip raises", True, True)

# Q161 quarantine
g = load("q161_a"); lq = g["load_with_quarantine"]
check("quarantine empty", lq("id,amount\n"), ([], [], {"rows": 0, "good": 0, "quarantined": 0}))
check("negative amount quarantined", lq("id,amount\n1,-5\n", max_bad_ratio=1.0)[1][0]["reason"], "bad amount")
check("exact ratio boundary passes", lq("id,amount\n1,x\n2,1\n3,1\n4,1\n5,1\n", max_bad_ratio=0.2)[2]["quarantined"], 1)
check("empty amount quarantined", lq("id,amount\n1,\n", max_bad_ratio=1.0)[1][0]["reason"], "bad amount")

print(sys.version.split()[0], "tests:", len(R), "passed:", sum(R))
