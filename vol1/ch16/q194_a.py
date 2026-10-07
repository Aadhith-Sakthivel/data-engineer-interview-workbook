import heapq

def top_k(orders, k):
    """k largest amounts; ties broken by lower order_id.
    Deterministic for any input order."""
    if k <= 0:
        return []
    return heapq.nsmallest(
        k, orders, key=lambda o: (-o["amount"], o["order_id"]))

def top_k_with_ties(orders, k):
    """Everything whose amount is in the top k distinct
    amounts (a 'dense' policy): may return more than k."""
    amounts = sorted({o["amount"] for o in orders},
                     reverse=True)[:k]
    keep = set(amounts)
    return sorted((o for o in orders if o["amount"] in keep),
                  key=lambda o: (-o["amount"], o["order_id"]))

pairs = [(5, 90), (3, 120), (8, 90), (1, 60), (2, 120), (9, 30)]
orders = [{"order_id": i, "amount": a} for i, a in pairs]
print([o["order_id"] for o in top_k(orders, 3)])
print([o["order_id"] for o in top_k_with_ties(orders, 2)])
print(top_k(orders, 0), top_k([], 3))
