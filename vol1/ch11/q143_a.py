ids = [5001, 5002, 5003]           # an iterable

it = iter(ids)                     # an iterator over the list
print(next(it), next(it))
print(list(it))                    # the rest
print(list(it))                    # exhausted: nothing left
print(list(ids), list(ids))        # the list is not consumed

print(iter(it) is it)              # its own iterator
try:
    next(it)
except StopIteration:
    print("StopIteration")
