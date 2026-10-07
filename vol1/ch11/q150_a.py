import json
from itertools import islice

def read_source(lines, log):
    log.append("opened")
    try:
        for line in lines:
            log.append("read")
            yield line
    finally:
        log.append("closed")        # runs even if abandoned

def parse(lines, rejects):
    for n, line in enumerate(lines, start=1):
        try:
            yield n, json.loads(line)
        except json.JSONDecodeError:
            rejects.append((n, "bad json"))

def validate(records, rejects):
    for n, rec in records:
        if not isinstance(rec.get("amount"), (int, float)):
            rejects.append((n, "bad amount"))
            continue
        yield rec

lines = ['{"id": 1, "amount": 10}', '{"id": 2, "amount": "x"}',
         'not json', '{"id": 4, "amount": 5.5}',
         '{"id": 5, "amount": 1}']
log, rejects = [], []
source = read_source(lines, log)
stream = validate(parse(source, rejects), rejects)

print([rec["id"] for rec in islice(stream, 2)])
print(rejects)
print(log.count("read"), "lines read;", log[-1])
source.close()                      # stop early, release source
print(log[-1])
