class Key(int):
    """An int that counts equality comparisons."""
    calls = 0
    def __eq__(self, other):
        Key.calls += 1
        return int.__eq__(self, other)
    __hash__ = int.__hash__

keys = [Key(n) for n in range(100_000)]
as_list, as_set = list(keys), set(keys)

Key.calls = 0
print(Key(-1) in as_list, Key.calls)
Key.calls = 0
print(Key(-1) in as_set, Key.calls)
