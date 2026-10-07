from dataclasses import dataclass

@dataclass(frozen=True)
class LoaderConfig:
    key: str
    required: tuple[str, ...]
    batch_size: int = 2

    def __post_init__(self):
        if self.batch_size < 1:
            raise ValueError("batch_size must be >= 1")
        if self.key not in self.required:
            raise ValueError("key must be a required field")

class InMemorySink:
    """Test double for a keyed table: upsert by key."""
    def __init__(self):
        self.rows, self.batches = {}, 0
    def upsert(self, key, rows):
        self.batches += 1
        for r in rows:
            self.rows[r[key]] = r

@dataclass
class LoadResult:
    loaded: int
    rejected: list

class RecordLoader:
    def __init__(self, config, sink):
        self.config, self.sink = config, sink

    def _problems(self, rec):
        return [f for f in self.config.required
                if rec.get(f) in (None, "")]

    def run(self, records):
        good, rejected = [], []
        for rec in records:
            missing = self._problems(rec)
            if missing:
                rec_key = rec.get(self.config.key)
                rejected.append((rec_key, missing))
            else:
                good.append(dict(rec))
        size = self.config.batch_size
        for i in range(0, len(good), size):
            self.sink.upsert(self.config.key, good[i:i + size])
        return LoadResult(len(good), rejected)

cfg = LoaderConfig(key="id", required=("id", "status"))
sink = InMemorySink()
loader = RecordLoader(cfg, sink)
records = [{"id": 1, "status": "NEW"},
           {"id": 2, "status": ""},
           {"id": 3, "status": "SHIPPED"},
           {"id": 1, "status": "PAID"}]
print(loader.run(records))
print(loader.run(records).loaded, sink.batches)
for key, row in sorted(sink.rows.items()):
    print(key, row)
