import unicodedata
from collections import Counter

SOURCE_RANK = {"crm": 1, "web": 2}        # lower wins a tie

def norm_email(raw):
    if raw is None:
        return None
    email = unicodedata.normalize("NFC", raw).strip().casefold()
    local, sep, domain = email.partition("@")
    if not (local and sep and domain and "." in domain):
        return None
    return email

def consolidate(records):
    """One customer per normalized email; latest updated_at
    wins, then source rank, then record id. Returns
    (customers, rejects, country_counts)."""
    best, rejects = {}, []
    for rec in records:
        email = norm_email(rec.get("email"))
        if email is None:
            rejects.append((rec["rec_id"], "BAD_EMAIL"))
            continue
        rank = (rec["updated_at"],
                -SOURCE_RANK[rec["source"]], -rec["rec_id"])
        current = best.get(email)
        if current is None or rank > current[0]:
            best[email] = (rank, rec)
    customers = {e: r for e, (_, r) in sorted(best.items())}
    countries = Counter(
        (r.get("country") or "UNKNOWN").strip().upper()
        for r in customers.values())
    return customers, rejects, countries

FIELDS = ("rec_id", "source", "email", "country", "updated_at")
RAW = [
    (1, "crm", "Asha.M@Example.com", "IN", "2026-03-01"),
    (2, "web", " asha.m@example.com", "in", "2026-03-05"),
    (3, "web", "d.okafor@example.com", "SG", "2026-03-02"),
    (4, "crm", "D.Okafor@example.com", "SG", "2026-03-02"),
    (5, "web", None, "GB", "2026-03-03"),
    (6, "crm", "mei.lin@example", None, "2026-03-04"),
    (7, "web", "k.sato@example.com", None, "2026-03-04"),
]
records = [dict(zip(FIELDS, row)) for row in RAW]
customers, rejects, countries = consolidate(records)
for email, rec in customers.items():
    print(email, rec["rec_id"], rec["source"])
print(rejects)
print(sorted(countries.items()))
