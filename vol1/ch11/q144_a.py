class FakeOrdersApi:
    """Stands in for a paginated HTTP API."""
    PAGES = {None: ([5001, 5002], "p2"), "p2": ([5003], "p3"),
             "p3": ([], None)}
    def __init__(self):
        self.calls = 0
    def fetch(self, token):
        self.calls += 1
        return self.PAGES[token]

class OrderIds:
    """Iterator over every order ID, one page at a time."""
    def __init__(self, api):
        self.api, self.token, self.done = api, None, False
        self.buffer = []
    def __iter__(self):
        return self
    def __next__(self):
        while not self.buffer:
            if self.done:
                raise StopIteration
            page, self.token = self.api.fetch(self.token)
            self.buffer = list(page)
            self.done = self.token is None
        return self.buffer.pop(0)

api = FakeOrdersApi()
ids = OrderIds(api)
print(next(ids), api.calls)        # one page fetched so far
print(list(ids), api.calls)        # remaining pages fetched
print(list(ids))                   # exhausted
