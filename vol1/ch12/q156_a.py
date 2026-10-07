import json

def strict_object(pairs):
    keys = [k for k, _ in pairs]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        raise ValueError(f"duplicate keys {dupes}")
    return dict(pairs)

def read_events(lines):
    good, bad = [], []
    for n, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line,
                             object_pairs_hook=strict_object)
            if not isinstance(rec, dict):
                raise ValueError("not a JSON object")
            good.append(rec)
        except ValueError as exc:        # incl. JSON errors
            msg = getattr(exc, "msg", str(exc))
            bad.append((n, type(exc).__name__, msg))
    return good, bad

data = ('{"id": 1, "amount": 5}\n'
        '{"id": 2, "amount": 7, "amount": 9}\n'   # dup key
        '[3, 4]\n'                                # array
        '{"id": 4, "amount": 1')                  # truncated
print(json.loads('{"a": 1, "a": 2}'))       # default: last wins
good, bad = read_events(data.splitlines())
print(good)
for b in bad:
    print(b)
