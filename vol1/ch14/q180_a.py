from typing import Protocol

class RatesClient(Protocol):
    def get_rate(self, currency: str) -> float: ...

class Converter:
    def __init__(self, client: RatesClient):
        self.client = client          # injected, not created

    def to_usd(self, amount: float, currency: str) -> float:
        if currency == "USD":
            return amount
        return round(amount * self.client.get_rate(currency), 2)

class FakeRates:                          # no network in tests
    def __init__(self, rates):
        self.rates, self.calls = rates, []
    def get_rate(self, currency):
        self.calls.append(currency)
        return self.rates[currency]

fake = FakeRates({"INR": 0.012, "SGD": 0.74})
conv = Converter(fake)
print(conv.to_usd(2400.0, "INR"), conv.to_usd(180.5, "SGD"),
      conv.to_usd(10.0, "USD"))
print(fake.calls)
try:
    conv.to_usd(5.0, "EUR")
except KeyError as exc:
    print("KeyError:", exc)
