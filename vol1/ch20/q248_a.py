source = {1: "10:00", 2: "10:00", 3: "10:00"}  # id: updated_at
target = {k: {"updated_at": v, "deleted": False}
          for k, v in source.items()}

del source[2]                                  # hard delete
source[3] = "11:00"                            # an update

# 1) Incremental extract by updated_at sees the update only
for k, ts in source.items():
    if ts > "10:00":
        target[k] = {"updated_at": ts, "deleted": False}
live = [k for k, r in target.items() if not r["deleted"]]
print("after incremental:", sorted(live))

# 2) Periodic key comparison finds keys missing at the source
missing = sorted(set(target) - set(source))
for k in missing:
    target[k]["deleted"] = True                # soft delete
print("keys gone from source:", missing)
live = [k for k, r in target.items() if not r["deleted"]]
print("after reconciliation:", sorted(live))

print("soft-deleted, kept for audit:",
      sorted(k for k, r in target.items() if r["deleted"]))
