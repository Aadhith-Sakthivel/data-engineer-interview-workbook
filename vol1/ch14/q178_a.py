class CsvReader:
    def __init__(self, lines):
        self.lines = lines
    def read(self):
        header, *rows = self.lines
        keys = header.split(",")
        return [dict(zip(keys, r.split(","))) for r in rows]

class ListReader:
    def __init__(self, records):
        self.records = records
    def read(self):
        return list(self.records)

class MemoryWriter:
    def __init__(self):
        self.written = []
    def write(self, rows):
        self.written.extend(rows)

class Loader:
    """Composes any reader with any writer."""
    def __init__(self, reader, writer, transform=None):
        self.reader, self.writer = reader, writer
        self.transform = transform or (lambda r: r)
    def run(self):
        rows = [self.transform(r) for r in self.reader.read()]
        self.writer.write(rows)
        return len(rows)

w = MemoryWriter()
print(Loader(CsvReader(["id,st", "1,new", "2,shipped"]), w,
             lambda r: {**r, "st": r["st"].upper()}).run())
print(Loader(ListReader([{"id": "3", "st": "NEW"}]), w).run())
for row in w.written:
    print(row)
