source = {1: ("IN", 400.0), 2: ("SG", 250.0), 3: ("XX", 300.0),
          4: ("GB", 150.0), 5: ("IN", 500.0)}
raw = list(source.items()) + [(5, ("IN", 500.0))]  # a retry
countries = {"IN", "SG", "GB"}                       # dimension

clean = {}
for oid, (c, amt) in raw:                  # dedupe by key
    clean[oid] = (c, amt)
mart = {oid: v for oid, v in clean.items()
        if v[0] in countries}              # inner join to dim

layers = [("source", list(source.items())), ("raw", raw),
          ("clean", list(clean.items())),
          ("mart", list(mart.items()))]
for name, rows in layers:
    print(f"{name:7} rows {len(rows)}  revenue "
          f"{sum(a for _, (_, a) in rows):7.1f}")
lost = sorted(set(clean) - set(mart))
print("lost between clean and mart:", lost,
      "country", clean[lost[0]][0])
