import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE inbox  (event_id TEXT PRIMARY KEY);
CREATE TABLE orders (order_id TEXT PRIMARY KEY,
                     status TEXT, version INT);
""")
UPSERT = """INSERT INTO orders VALUES (?, ?, ?)
  ON CONFLICT(order_id) DO UPDATE
  SET status = excluded.status, version = excluded.version
  WHERE excluded.version > orders.version"""

def handle(ev):
    """Apply an event at most once, in one local transaction."""
    with db:                       # commits or rolls back both
        new = db.execute("INSERT OR IGNORE INTO inbox "
                         "VALUES (?)", (ev["id"],)).rowcount
        if not new:
            return "duplicate"
        n = db.execute(UPSERT, (ev["order"], ev["status"],
                                ev["v"])).rowcount
        return "applied" if n else "stale"

events = [("e1", "PAID", 2), ("e2", "SHIPPED", 3),
          ("e1", "PAID", 2), ("e0", "PLACED", 1)]
print([handle({"id": i, "order": "o1", "status": s, "v": v})
       for i, s, v in events])
print(db.execute("SELECT * FROM orders").fetchall())
