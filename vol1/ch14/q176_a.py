from datetime import date

class Order:
    def __init__(self, order_id, order_date, total):
        self.order_id, self.order_date = order_id, order_date
        self.total = total

    @classmethod
    def from_csv_row(cls, row):          # alternative ctor
        return cls(int(row["id"]),
                   date.fromisoformat(row["date"]),
                   float(row["total"]))

    @staticmethod
    def is_valid_total(value):           # no self, no cls
        return value >= 0

    def net(self, discount=0.0):         # uses instance state
        return self.total - discount

o = Order.from_csv_row({"id": "5001", "date": "2026-03-01",
                        "total": "2400.00"})
print(type(o).__name__, o.order_id, o.order_date, o.net(200.0))
print(Order.is_valid_total(-1.0), o.is_valid_total(5))

class ReturnOrder(Order):
    pass
print(type(ReturnOrder.from_csv_row(
    {"id": "9", "date": "2026-03-02", "total": "5"})).__name__)
