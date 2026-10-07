import json

orders = [{"id": 1, "total": 10.5}, {"id": 2, "total": None}]

as_json = json.dumps(orders)                     # one document
as_jsonl = "\n".join(json.dumps(o) for o in orders) + "\n"
print(as_json)
print(as_jsonl, end="")

print(json.loads(as_json) == orders)
print([json.loads(line) for line in as_jsonl.splitlines()]
      == orders)

try:
    json.loads(as_jsonl)                     # not one document
except json.JSONDecodeError as exc:
    print("JSONDecodeError:", exc.msg)
