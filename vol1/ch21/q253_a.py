import textwrap
from graphlib import TopologicalSorter, CycleError

# task -> tasks it depends on
pipeline = {
    "extract_orders": set(),
    "extract_customers": set(),
    "clean_orders": {"extract_orders"},
    "build_mart": {"clean_orders", "extract_customers"},
    "publish": {"build_mart"},
}
ts = TopologicalSorter(pipeline)
ts.prepare()
wave = 1
while ts.is_active():
    ready = sorted(ts.get_ready())       # may run in parallel
    print(f"wave {wave}: {ready}")
    ts.done(*ready)
    wave += 1

pipeline["extract_orders"] = {"publish"}  # an accidental loop
try:
    list(TopologicalSorter(pipeline).static_order())
except CycleError as e:
    path = " -> ".join(e.args[1])
    print("CycleError:", textwrap.fill(path, 50,
                                       subsequent_indent="  "))
