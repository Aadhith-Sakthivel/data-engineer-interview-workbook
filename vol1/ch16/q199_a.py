import math

def reconcile(source, target, key="id", tol=1e-9):
    """Compare two record lists by key. Returns a dict of
    sorted discrepancies. NULL == NULL; floats compared with
    a relative tolerance; duplicate keys are reported."""
    def index(rows, side, report):
        out = {}
        for r in rows:
            k = r[key]
            if k in out:
                report["duplicates"].append((side, k))
            out[k] = r
        return out
    report = {"missing_in_target": [], "missing_in_source": [],
              "mismatched": [], "duplicates": []}
    src = index(source, "source", report)
    tgt = index(target, "target", report)
    report["missing_in_target"] = sorted(src.keys()
                                         - tgt.keys())
    report["missing_in_source"] = sorted(tgt.keys()
                                         - src.keys())
    for k in sorted(src.keys() & tgt.keys()):
        for field in sorted(src[k].keys() | tgt[k].keys()):
            a, b = src[k].get(field), tgt[k].get(field)
            floats = (isinstance(a, float)
                      and isinstance(b, float))
            same = (a == b) or (floats and
                                math.isclose(a, b, rel_tol=tol))
            if not same:
                report["mismatched"].append((k, field, a, b))
    return report

source = [{"id": 1, "amt": 10.1 + 20.2, "tier": None},
          {"id": 2, "amt": 5.0, "tier": "GOLD"},
          {"id": 3, "amt": 7.0, "tier": "NEW"}]
target = [{"id": 1, "amt": 30.3, "tier": None},
          {"id": 2, "amt": 5.0, "tier": "gold"},
          {"id": 4, "amt": 1.0, "tier": None},
          {"id": 4, "amt": 1.0, "tier": None}]
for name, items in reconcile(source, target).items():
    print(name, items)
