def load(value, steps):
    try:
        steps.append("try")
        amount = float(value)
    except ValueError:
        steps.append("except")
        amount = None
    else:
        steps.append("else")              # only if no exception
    finally:
        steps.append("finally")           # always
    return amount

for value in ("12.5", "abc", None):
    steps = []
    try:
        print(repr(load(value, steps)), steps)
    except TypeError:                     # not handled in load
        print("TypeError escaped", steps)
