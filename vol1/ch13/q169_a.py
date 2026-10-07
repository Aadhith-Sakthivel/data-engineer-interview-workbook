import contextlib, os, tempfile

path = os.path.join(tempfile.mkdtemp(), "out.csv")
try:
    with open(path, "w", encoding="utf-8") as f:
        f.write("id\n1\n")
        raise RuntimeError("failure mid-write")
except RuntimeError as exc:
    print(exc, "| closed:", f.closed)

events = []

@contextlib.contextmanager
def staging_table(name):
    events.append(f"create {name}")
    try:
        yield name
    finally:
        events.append(f"drop {name}")      # success or error

try:
    with staging_table("stg_orders") as t:
        events.append(f"load {t}")
        raise ValueError("bad batch")
except ValueError:
    pass
print(events)

with contextlib.ExitStack() as stack:
    names = [stack.enter_context(staging_table(n))
             for n in ("stg_a", "stg_b")]
    events.clear()
print(events)                              # dropped in reverse
