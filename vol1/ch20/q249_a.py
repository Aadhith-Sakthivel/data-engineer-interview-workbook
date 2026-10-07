import json, os, shutil, tempfile

root = tempfile.mkdtemp()
def current():
    """Readers follow the pointer file to the live version."""
    with open(os.path.join(root, "CURRENT")) as f:
        v = f.read()
    with open(os.path.join(root, v, "data.json")) as f:
        return v, json.load(f)

def publish(version, rows, fail_before_commit=False):
    stage = os.path.join(root, version)
    shutil.rmtree(stage, ignore_errors=True)   # leftovers of a
    os.makedirs(stage)                         # failed attempt
    with open(os.path.join(stage, "data.json"), "w") as f:
        json.dump(rows, f)                  # 1. write staged
    if fail_before_commit:
        raise RuntimeError("crash before commit")
    tmp = os.path.join(root, "CURRENT.tmp")
    with open(tmp, "w") as f:
        f.write(version)
    os.replace(tmp, os.path.join(root, "CURRENT"))  # 2. commit

publish("v1", [1, 2, 3])
try:
    publish("v2", [1, 2], fail_before_commit=True)
except RuntimeError as e:
    print(e, "| readers see:", current())
publish("v2", [1, 2])                           # plain rerun
print("readers see:", current())
print("left for cleanup:", sorted(set(os.listdir(root))
                                  - {"CURRENT", "v2"}))
