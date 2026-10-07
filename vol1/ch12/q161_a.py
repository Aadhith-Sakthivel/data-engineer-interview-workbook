import csv, io, json

def load_with_quarantine(text, max_bad_ratio=0.2):
    good, quarantine = [], []
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        reason = None
        if None in row or None in row.values():
            reason = "wrong field count"
        elif not row["amount"].replace(".", "", 1).isdigit():
            reason = "bad amount"
        if reason:
            quarantine.append({"line": reader.line_num,
                               "reason": reason, "raw": row})
        else:
            good.append({**row, "amount": float(row["amount"])})
    seen = len(good) + len(quarantine)
    metrics = {"rows": seen, "good": len(good),
               "quarantined": len(quarantine)}
    if seen and len(quarantine) / seen > max_bad_ratio:
        raise RuntimeError(f"too many bad rows: {metrics}")
    return good, quarantine, metrics

text = ("id,amount\n1,10.5\n2,abc\n3,7\n4\n5,1\n6,2\n7,3\n"
        "8,4\n9,5\n10,6\n")
good, quarantine, metrics = load_with_quarantine(text)
print(json.dumps(metrics))
for q in quarantine:
    print(q["line"], q["reason"])
try:
    load_with_quarantine("id,amount\n1,x\n2,y\n3,1\n")
except RuntimeError as exc:
    print("RuntimeError:")
    print(" ", exc)
