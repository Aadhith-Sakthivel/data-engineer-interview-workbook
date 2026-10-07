names = ["id", "status", "total"]
values = ["5001", "DELIVERED"]            # one value missing

print(dict(zip(names, values)))           # silently truncated

try:
    dict(zip(names, values, strict=True))
except ValueError as exc:
    print("ValueError:", exc)

lines = ["id,status", "5001,DELIVERED", "5002"]
for line_no, line in enumerate(lines, start=1):
    fields = line.split(",")
    if len(fields) != 2:
        print(f"line {line_no}: expected 2 fields, "
              f"got {len(fields)}")
