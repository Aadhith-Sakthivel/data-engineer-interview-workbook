from itertools import islice, chain, count, groupby, accumulate

day1 = [("IN", 120.0), ("SG", 80.0)]
day2 = [("IN", 30.0), ("GB", 55.0)]
for rec in chain(day1, day2):          # one stream, no copy
    print(rec)

ids = count(start=1000)                # infinite: bound it
print(list(islice(ids, 3)))

amounts = [120.0, 80.0, 30.0, 55.0]
print(list(accumulate(amounts)))       # running total

by_country = sorted(chain(day1, day2))
print([(k, sum(a for _, a in g))
       for k, g in groupby(by_country, key=lambda r: r[0])])
