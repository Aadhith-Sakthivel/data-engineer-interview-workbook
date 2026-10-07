from datetime import datetime

class Watermark:
    """High-water mark that can only move forward."""
    def __init__(self, value: datetime):
        self._value = value

    @property
    def value(self):
        return self._value

    def advance(self, new_value: datetime):
        if new_value < self._value:
            raise ValueError(
                f"cannot move back to {new_value:%Y-%m-%d}")
        self._value = new_value

wm = Watermark(datetime(2026, 4, 1))
wm.advance(datetime(2026, 4, 10))
print(wm.value)
try:
    wm.advance(datetime(2026, 3, 31))
except ValueError as exc:
    print("ValueError:", exc)
try:
    wm.value = datetime(2020, 1, 1)
except AttributeError:
    print("AttributeError: value is read-only")
print(wm.value)
