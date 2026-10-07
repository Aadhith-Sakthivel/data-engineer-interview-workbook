from itertools import islice

def chunked(iterable, size):
    """Yield lists of up to `size` items (portable to 3.11)."""
    if size < 1:
        raise ValueError("size must be >= 1")
    it = iter(iterable)
    while chunk := list(islice(it, size)):
        yield chunk

committed = []
def load_chunk(batch_no, rows):
    # One transaction per chunk: all rows or none.
    committed.append((batch_no, len(rows)))

rows = (f"order-{n}" for n in range(1, 11))   # 10 rows, lazy
for batch_no, chunk in enumerate(chunked(rows, 4), start=1):
    load_chunk(batch_no, chunk)
print(committed)
print(list(chunked([], 4)))
