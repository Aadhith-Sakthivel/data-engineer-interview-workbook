import gzip, io, os, tempfile

path = os.path.join(tempfile.mkdtemp(), "events.csv.gz")
with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
    f.write("id,type\n")
    for n in range(1, 100_001):
        f.write(f"{n},{'VIEW' if n % 3 else 'LOGIN'}\n")

count = 0
with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
    next(f)                                  # header
    for line in f:                           # streamed
        count += 1
print(count)

raw = gzip.decompress(open(path, "rb").read())
print(f"{len(raw) / os.path.getsize(path):.1f}x smaller")

try:
    gzip.decompress(open(path, "rb").read()[:-20])   # truncated
except EOFError:
    print("EOFError: truncated file detected")
