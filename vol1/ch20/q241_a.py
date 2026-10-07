# Source rows: (id, minutes after 10:00). Rows 3 and 6 commit
# late: visible only after the first extract, with old times.
first_view = [(1, 0), (2, 5), (4, 5)]
later_view = first_view + [(3, 4), (6, 5), (5, 7)]

def run(inclusive, overlap):
    target, wm = {}, -1
    for view in (first_view, later_view):
        low = wm - overlap
        batch = [r for r in view
                 if (r[1] >= low if inclusive else r[1] > low)]
        for rid, ts in batch:
            target[rid] = ts              # idempotent upsert
        wm = max([wm] + [ts for _, ts in batch])
    return sorted(target), wm

for inclusive, overlap in [(False, 0), (True, 0), (True, 5)]:
    ids, wm = run(inclusive, overlap)
    op = ">=" if inclusive else "> "
    print(f"{op} overlap {overlap} min: loaded {ids}, "
          f"wm 10:{wm:02}")
