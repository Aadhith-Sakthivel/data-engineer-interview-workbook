import json

FILES = {"f1": ['{"id":1,"amt":5}', '{"id":2,"amt":oops}'],
         "f2": ['{"id":3,"amt":7}'],
         "f3": ['{"id":1,"amt":6}']}

def run(state, crash_after_write=None):
    """Process files not yet in the done-manifest, in name
    order. Upsert by id (idempotent); bad lines go to
    quarantine. A file is marked done only after its write."""
    for name in sorted(FILES):
        if name in state["done"]:
            continue
        for n, line in enumerate(FILES[name], 1):
            try:
                rec = json.loads(line)
                state["target"][rec["id"]] = rec["amt"]
            except (ValueError, KeyError) as exc:
                bad = (name, n, type(exc).__name__)
                if bad not in state["quarantine"]:
                    state["quarantine"].append(bad)
        if name == crash_after_write:
            raise RuntimeError(f"crash after writing {name}")
        state["done"].append(name)       # commit progress

state = {"done": [], "target": {}, "quarantine": []}
try:
    run(state, crash_after_write="f2")
except RuntimeError as exc:
    print(exc, "| done:", state["done"])
run(state)                                # restart: redoes f2
print("target:", state["target"])
print("done:", state["done"])
print("quarantine:", state["quarantine"])
clean = {"done": [], "target": {}, "quarantine": []}
run(clean)
print("same as a run with no crash:", clean == state)
