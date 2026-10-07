class Batch:
    source = "orders"                 # class attribute: shared
    tags = []                         # shared and mutable!

    def __init__(self, batch_id, rows):
        self.batch_id = batch_id      # instance attributes
        self.rows = list(rows)        # own copy of the input

    def size(self):
        return len(self.rows)

a = Batch(1, [10, 20])
b = Batch(2, [30])
print(a.size(), b.size(), a.source, b.source)

a.tags.append("late")                 # mutates the class list
print(b.tags, Batch.tags)

a.source = "payments"                 # creates an instance attr
print(a.source, b.source, Batch.source)
