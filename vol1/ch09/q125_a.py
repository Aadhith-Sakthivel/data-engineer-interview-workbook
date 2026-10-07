seen = {("C1", ("2026-03", "IN"))}
print(("C1", ("2026-03", "IN")) in seen)

for bad in (["C1"], {"id": "C1"}, ("C1", ["x"])):
    try:
        hash(bad)
    except TypeError as exc:
        print(type(bad).__name__, "->", exc)

tags = frozenset({"gift", "priority"})
print(tags in {frozenset({"priority", "gift"})})
