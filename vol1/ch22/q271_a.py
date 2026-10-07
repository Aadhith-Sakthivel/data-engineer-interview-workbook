# Dataset lineage captured from pipeline runs: job -> (in, out).
# The spreadsheet upload is done by hand, so no tool records it.
captured = {
    "load_orders":  (["src.orders"], ["raw.orders"]),
    "clean_orders": (["raw.orders"], ["clean.orders"]),
    "load_fx":      (["src.fx_rates"], ["raw.fx_rates"]),
    "build_rev":    (["clean.orders", "raw.fx_rates"],
                     ["mart.revenue"]),
}
manual = {"upload_targets": (["finance.xlsx"],
                             ["mart.targets"])}

def upstream(dataset, jobs):
    seen, stack = set(), [dataset]
    while stack:
        d = stack.pop()
        for ins, outs in jobs.values():
            if d in outs:
                for i in ins:
                    if i not in seen:
                        seen.add(i)
                        stack.append(i)
    return sorted(seen)

def downstream(dataset, jobs):
    seen, stack = set(), [dataset]
    while stack:
        d = stack.pop()
        for ins, outs in jobs.values():
            if d in ins:
                for o in outs:
                    if o not in seen:
                        seen.add(o)
                        stack.append(o)
    return sorted(seen)

print("upstream of mart.revenue:")
for d in upstream("mart.revenue", captured):
    print("  ", d)
print("downstream of src.orders:",
      ", ".join(downstream("src.orders", captured)))
print("upstream of mart.targets (captured):",
      upstream("mart.targets", captured))
print("upstream of mart.targets (actual):",
      upstream("mart.targets", {**captured, **manual}))
