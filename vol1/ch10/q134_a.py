def describe(*args, **kwargs):
    return f"args={args} kwargs={kwargs}"

print(describe(1, 2, status="NEW"))

def load(table, *columns, where=None):
    cols = ", ".join(columns) or "*"
    clause = f" WHERE {where}" if where else ""
    return f"SELECT {cols} FROM {table}{clause}"

print(load("orders"))
print(load("orders", "id", "status", where="status = 'NEW'"))

filters = {"where": "id > 10"}
print(load("orders", *["id"], **filters))

try:
    load("orders", wher="id > 10")        # typo in a keyword
except TypeError as exc:
    print("TypeError:", exc)
