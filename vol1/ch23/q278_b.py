import hashlib, hmac, os

# Demo only: in production the key is injected from a secret
# store, never set in code. This value is fake.
os.environ.setdefault("PSEUDONYM_KEY", "fake-key-book-only")
KEY = os.environ["PSEUDONYM_KEY"].encode()

def pseudonym(email):
    """Keyed hash: stable for joins; without the key it can't
    be matched by guessing, unlike a plain hash."""
    norm = email.strip().lower()
    return hmac.new(KEY, norm.encode(), hashlib.sha256) \
               .hexdigest()[:16]

a = pseudonym("asha.m@example.com")
b = pseudonym(" Asha.M@example.com ")
print("same person, same token:", a == b)
# An attacker holds stored tokens and hashes candidate emails
def h(e): return hashlib.sha256(e.encode()).hexdigest()[:16]
stored_plain = h("asha.m@example.com")      # unkeyed token
guesses = ["rahul.v@example.com", "asha.m@example.com"]
print("plain token reversed:",
      [g for g in guesses if h(g) == stored_plain])
print("keyed token reversed:",
      [g for g in guesses if h(g) == a])

# Minimization: keep only the fields the use case needs
row = {"customer_id": 101, "email": "asha.m@example.com",
       "birth_date": "1990-04-02", "country": "IN"}
out = {k: row[k] for k in ("customer_id", "country")}
out["email_token"] = pseudonym(row["email"])
print(sorted(out))
