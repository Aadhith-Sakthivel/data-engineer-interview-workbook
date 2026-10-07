def flatten(record, prefix=""):
    """Flatten nested dicts/lists into dotted keys:
    {"a": {"b": 1}, "c": [5]} -> {"a.b": 1, "c[0]": 5}.
    Raises if two paths produce the same key."""
    out = {}
    def put(key, value):
        if key in out:
            raise ValueError(f"key collision: {key!r}")
        out[key] = value
    def walk(value, path):
        if isinstance(value, dict):
            if not value and path:
                put(path, {})
            for k, v in value.items():
                walk(v, f"{path}.{k}" if path else str(k))
        elif isinstance(value, list):
            if not value:
                put(path, [])
            for i, v in enumerate(value):
                walk(v, f"{path}[{i}]")
        else:
            put(path, value)
    walk(record, prefix)
    return out

event = {"id": 7, "customer": {"id": 101, "tags": ["vip"]},
         "items": [{"sku": "P1", "qty": 2}, {"sku": "P2"}],
         "meta": {}, "note": None}
for key, value in flatten(event).items():
    print(key, "=", value)
try:
    flatten({"a.b": 1, "a": {"b": 2}})
except ValueError as exc:
    print("ValueError:", exc)
