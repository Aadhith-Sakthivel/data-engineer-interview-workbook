from dataclasses import dataclass, field, FrozenInstanceError

@dataclass
class LoadConfig:
    table: str
    batch_size: int = 500
    columns: list[str] = field(default_factory=list)

a = LoadConfig("dw_orders")
b = LoadConfig("dw_orders")
a.columns.append("id")
print(a)
print(b.columns, a == LoadConfig("dw_orders", 500, ["id"]))

try:
    @dataclass
    class Bad:
        columns: list = []
except ValueError as exc:
    print("ValueError:", "default_factory" in str(exc))

@dataclass(frozen=True)
class RunKey:
    job: str
    run_date: str

key = RunKey("orders", "2026-04-10")
print(key in {RunKey("orders", "2026-04-10")})
try:
    key.run_date = "2026-04-11"
except FrozenInstanceError:
    print("FrozenInstanceError: RunKey is immutable")
