"""Edge-case tests for Chapter 9 code blocks (table-driven)."""
import contextlib, io, runpy, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.exists(os.path.join(HERE, "q121_a.py")) \
    else os.path.join(HERE, "..", "..", "vol1", os.path.basename(HERE))
def load(name):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(os.path.join(CODE, name + ".py"))
results = []
def check(label, got, want):
    ok = got == want
    results.append((label, ok))
    if not ok:
        print("FAIL", label, "got", got, "want", want)

# Q122 order-preserving dedupe
for label, data, want in [
    ("empty", [], []), ("single", ["a"], ["a"]),
    ("all dup", ["a", "a"], ["a"]),
    ("None kept", [None, "a", None], [None, "a"]),
]:
    check("q122 " + label, list(dict.fromkeys(data)), want)

# Q127 dig
dig = load("q127_a")["dig"]
rec = {"a": {"b": [10, None]}, "n": None}
for label, path, want in [
    ("hit", ("a", "b", 0), 10), ("missing key", ("x",), "D"),
    ("index out of range", ("a", "b", 5), "D"),
    ("explicit None value", ("a", "b", 1), "D"),
    ("None mid-path", ("n", "z"), "D"),
    ("wrong type", ("a", "b", "k"), "D"), ("empty path", (), rec),
]:
    check("q127 " + label, dig(rec, *path, default="D"), want)
check("q127 empty record", dig({}, "a", default=0), 0)

# Q128 parser
p = load("q128_a")["parse_order_ref"]
for label, ref, want in [
    ("ok", "ORD-IN-2026-000001", ("IN", 2026, "000001")),
    ("spaces", "\tORD-GB-2025-123456\n", ("GB", 2025, "123456")),
    ("lowercase", "ord-in-2026-000001", ValueError),
    ("empty", "", ValueError), ("short seq", "ORD-IN-2026-12", ValueError),
    ("unicode digits", "ORD-IN-2026-\u0661" * 1, ValueError),
    ("trailing", "ORD-IN-2026-000001X", ValueError),
]:
    try:
        got = p(ref)
    except ValueError:
        got = ValueError
    check("q128 " + label, got, want)

# Q129 normalisation
g = load("q129_a")
cd, mk = g["clean_display"], g["match_key"]
for label, s, want in [
    ("empty", "", ""), ("only spaces", "   ", ""),
    ("tabs/newlines", "A\t\nB", "A B"),
    ("decomposed", "Jose\u0301", "Jos\u00e9"),
]:
    check("q129 clean " + label, cd(s), want)
check("q129 key casefold", mk("STRASSE") == mk("stra\u00dfe"), True)
check("q129 accents kept distinct", mk("Jose") == mk("Jos\u00e9"), False)
check("q129 idempotent", cd(cd(" a  b ")), cd(" a  b "))

# Q130 Counter on empty / missing
from collections import Counter
check("q130 empty", Counter([]).most_common(), [])
check("q130 tie order = first seen",
      Counter(["b", "a", "a", "b", "c"]).most_common(), [("b", 2), ("a", 2), ("c", 1)])

# Q132 consolidate
g = load("q132_a")
con = g["consolidate"]
cust, rej, cnt = con([])
check("q132 empty", (cust, rej, dict(cnt)), ({}, [], {}))
bad = [{"rec_id": 1, "source": "web", "email": "x", "country": "IN",
        "updated_at": "2026-01-01"},
       {"rec_id": 2, "source": "crm", "email": None, "country": None,
        "updated_at": "2026-01-01"}]
cust, rej, cnt = con(bad)
check("q132 all invalid", (cust, rej), ({}, [(1, "BAD_EMAIL"), (2, "BAD_EMAIL")]))
tie = [{"rec_id": 9, "source": "web", "email": "a@example.com", "country": "IN",
        "updated_at": "2026-01-01"},
       {"rec_id": 3, "source": "web", "email": "A@EXAMPLE.COM", "country": "SG",
        "updated_at": "2026-01-01"}]
cust, rej, cnt = con(tie)
check("q132 full tie -> lower rec_id", cust["a@example.com"]["rec_id"], 3)
check("q132 order independent",
      con(list(reversed(tie)))[0]["a@example.com"]["rec_id"], 3)
check("q132 whitespace country",
      dict(con([{"rec_id": 1, "source": "crm", "email": "a@example.com",
                 "country": " in ", "updated_at": "x"}])[2]), {"IN": 1})
dec = [{"rec_id": 1, "source": "crm", "email": "jose\u0301@x.io",
        "country": "ES", "updated_at": "1"},
       {"rec_id": 2, "source": "crm", "email": "jos\u00e9@x.io",
        "country": "ES", "updated_at": "2"}]
check("q132 NFC merges", len(con(dec)[0]), 1)
g = load("q132_a")
check("q132 input not mutated",
      g["records"][1]["email"], " asha.m@example.com")

print(sys.version.split()[0], "tests:", len(results),
      "passed:", sum(ok for _, ok in results))
