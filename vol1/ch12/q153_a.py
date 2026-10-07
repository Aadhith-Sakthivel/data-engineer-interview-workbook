import csv, os, tempfile

rows = [
    {"order_id": "5001", "note": 'left "at" door, gate 2'},
    {"order_id": "5002", "note": "line one\nline two"},
    {"order_id": "5003", "note": "Jos\u00e9"},
]
path = os.path.join(tempfile.mkdtemp(), "orders.csv")
with open(path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["order_id", "note"])
    writer.writeheader()
    writer.writerows(rows)

with open(path, encoding="utf-8", newline="") as f:
    back = list(csv.DictReader(f))
print(back == rows, len(back))

with open(path, "rb") as f:
    print(f.read()[:45])

bom_path = path + ".bom"
with open(bom_path, "w", encoding="utf-8-sig", newline="") as f:
    f.write("order_id\n5001\n")
with open(bom_path, encoding="utf-8", newline="") as f:
    print(next(csv.reader(f)))              # BOM kept in name
with open(bom_path, encoding="utf-8-sig", newline="") as f:
    print(next(csv.reader(f)))
