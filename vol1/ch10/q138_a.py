def is_valid(row):
    print("  checking", row["id"])
    return row["total"] >= 0

rows = [{"id": 1, "total": 10}, {"id": 2, "total": -5},
        {"id": 3, "total": 7}]

print(all(is_valid(r) for r in rows))    # stops at id 2
print(any(r["total"] < 0 for r in rows))

empty = []
print(all(is_valid(r) for r in empty))   # True: nothing failed
print(any(is_valid(r) for r in empty))   # False

def batch_ok(batch):
    return (len(batch) > 0
            and all(r["total"] >= 0 for r in batch))
print(batch_ok(empty))
