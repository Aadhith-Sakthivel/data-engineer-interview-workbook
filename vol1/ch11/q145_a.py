def parse_lines(lines):
    for line_no, line in enumerate(lines, start=1):
        print(f"  parsing line {line_no}")
        order_id, status = line.split(",")
        yield int(order_id), status.strip()

raw = ["5001, DELIVERED", "5002, SHIPPED", "5003, PLACED"]
gen = parse_lines(raw)
print("created:", type(gen).__name__)    # nothing parsed yet
print(next(gen))
for record in gen:
    print(record)
