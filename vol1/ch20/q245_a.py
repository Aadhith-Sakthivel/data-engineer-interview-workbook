import hashlib, uuid

def batch_id(source, start, end):
    """Same logical input -> same id, on every rerun."""
    text = f"{source}|{start}|{end}"
    return hashlib.sha256(text.encode()).hexdigest()[:12]

def load(target, source, start, end, rows):
    """Replace everything previously written by this batch."""
    bid = batch_id(source, start, end)
    target[:] = [r for r in target if r["batch_id"] != bid]
    target.extend({**r, "batch_id": bid} for r in rows)

rows = [{"order_id": 1}, {"order_id": 2}]
t = []
load(t, "orders_db", "2026-03-01", "2026-03-02", rows)
load(t, "orders_db", "2026-03-01", "2026-03-02", rows)  # rerun
print("rows after rerun:", len(t), "| id:", t[0]["batch_id"])

a, b = uuid.uuid4().hex[:12], uuid.uuid4().hex[:12]
print("random ids equal across reruns:", a == b)
