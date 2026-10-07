import csv, json, os, tempfile

tmp = tempfile.mkdtemp()
csv_path = os.path.join(tmp, "orders.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    f.write('order_id,status,note\n'
            '5001,DELIVERED,"left, at door"\n'
            '5002,SHIPPED,\n')

with open(csv_path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):            # one row at a time
        print(row["order_id"], repr(row["note"]))

jsonl_path = os.path.join(tmp, "events.jsonl")
with open(jsonl_path, "w", encoding="utf-8") as f:
    f.write('{"id": 1, "type": "LOGIN"}\n'
            '\n'
            '{"id": 2, "type": "VIEW"\n'        # missing brace
            '{"id": 3, "type": "VIEW"}\n')

def read_jsonl(path, errors):
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue                      # blank line
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append((line_no, exc.msg))

errors = []
print([e["id"] for e in read_jsonl(jsonl_path, errors)])
print(errors)
