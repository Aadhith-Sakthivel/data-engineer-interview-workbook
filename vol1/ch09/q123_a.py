prices = {
    ("P1", "2026-03"): 12.50,
    ("P1", "2026-04"): 13.00,
}
print(prices[("P1", "2026-04")])
print(prices.get(("P2", "2026-04")))
print(prices.get(("P2", "2026-04"), "MISSING"))
try:
    prices[("P2", "2026-04")]
except KeyError as exc:
    print("KeyError:", exc)

# Keys that compare equal are the same key.
codes = {1: "int", 1.0: "float", True: "bool"}
print(codes)
